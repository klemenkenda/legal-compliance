"""Offline tests of the PISRS and CELLAR clients using httpx.MockTransport."""

import httpx
import pytest

from legal_compliance_mcp.eurlex import EurLexClient, EurLexError, normalize_celex
from legal_compliance_mcp.pisrs import PisrsClient, PisrsError


def test_normalize_celex():
    assert normalize_celex("celex:32024r1689") == "32024R1689"
    assert normalize_celex("02024R1689-20260727") == "02024R1689-20260727"
    with pytest.raises(EurLexError):
        normalize_celex("2024/1689")


def _pisrs(handler, tmp_path, key="k"):
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    return PisrsClient(api_key=key, client=client, cache_dir=tmp_path)


async def test_pisrs_requires_key(tmp_path):
    c = _pisrs(lambda r: httpx.Response(200, json={}), tmp_path, key="")
    with pytest.raises(PisrsError, match="PISRS_API_KEY"):
        await c.get_act("ZAKO7733")


async def test_pisrs_code_lists_are_public(tmp_path):
    seen = {}

    def handler(request):
        seen["key"] = request.headers.get("X-API-Key")
        return httpx.Response(200, json={"data": [{"id": 38}]})

    c = _pisrs(handler, tmp_path, key="")
    assert (await c.code_lists())["data"][0]["id"] == 38
    assert seen["key"] is None


async def test_pisrs_498_is_explained(tmp_path):
    c = _pisrs(lambda r: httpx.Response(498, text="Za dostop ... API žeton!"), tmp_path)
    with pytest.raises(PisrsError, match="HTTP 498"):
        await c.get_act("ZAKO7733")


async def test_pisrs_find_acts_matches_abbreviation_and_caches(tmp_path):
    calls = []
    lists = {
        "/extapi/predpis/register-predpisov/seznam": [
            {"naziv": "Zakon o varstvu osebnih podatkov (ZVOP-2)", "mopedId": "ZAKO7959"},
            {"naziv": "Zakon o spremembah Zakona o varstvu osebnih podatkov (ZVOP-2A)", "mopedId": "ZAKO9999"},
            {"naziv": "Zakon o znanstvenoraziskovalni in inovacijski dejavnosti (ZZrID)", "mopedId": "ZAKO7733"},
        ],
    }

    def handler(request):
        calls.append(request.url.path)
        assert request.headers["X-API-Key"] == "k"
        return httpx.Response(200, json=lists.get(request.url.path, []))

    c = _pisrs(handler, tmp_path)
    res = await c.find_acts("zvop-2", collections=["register-predpisov"])
    assert res["results"][0]["mopedId"] == "ZAKO7959"
    assert res["results"][0]["exact_abbreviation_match"] is True
    assert res["results"][0]["links"]["web"].endswith("id=ZAKO7959")
    await c.find_acts("varstvu", collections=["register-predpisov"])
    assert len(calls) == 1  # second search served from cache
    assert any(tmp_path.iterdir())


async def test_pisrs_get_act_tries_collections(tmp_path):
    def handler(request):
        if request.url.path.endswith("/neveljavni-predpisi"):
            return httpx.Response(200, json={"data": [{"mopedId": "ZAKO1", "naziv": "Old"}]})
        return httpx.Response(200, json={"data": []})

    res = await _pisrs(handler, tmp_path).get_act("ZAKO1")
    assert res["collection"] == "neveljavni-predpisi"


async def test_pisrs_get_text_article(tmp_path):
    html = "<p>68. člen</p><p>(a)</p><p>69. člen</p><p>(pogoji)</p><p>(1) Besedilo.</p><p>70. člen</p>"
    c = _pisrs(lambda r: httpx.Response(200, text=html), tmp_path)
    res = await c.get_text(123, article="69")
    assert res["found"] and "pogoji" in res["text"] and "70. člen" not in res["text"]


def _sparql_response(rows):
    return httpx.Response(200, json={"results": {"bindings": [
        {k: {"value": v} for k, v in row.items()} for row in rows
    ]}})


async def test_eurlex_lookup_assembles_metadata():
    answers = iter([
        [{"title": "Artificial Intelligence Act", "date": "2024-06-13", "inforce": "1", "eif": "2024-08-01"}],
        [{"c": "02024R1689-20240712"}, {"c": "02024R1689-20260727"}],
        [{"c": "32026R1744", "date": "2026-07-08", "title": "Digital Omnibus on AI"}],
    ])

    def handler(request):
        assert request.url.path.endswith("/sparql")
        from urllib.parse import parse_qs

        query = parse_qs(request.content.decode())["query"][0]
        assert "STRSTARTS" not in query
        if "SELECT DISTINCT ?c WHERE" in query:
            assert "act_consolidated_based_on_resource_legal" in query
            assert '"32024R1689"^^xsd:string' in query
        return _sparql_response(next(answers))

    c = EurLexClient(client=httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    res = await c.lookup("32024R1689")
    assert res["in_force"] is True
    assert res["latest_consolidated_version"] == "02024R1689-20260727"
    assert res["amended_by"][0]["celex"] == "32026R1744"
    assert "CELEX:32024R1689" in res["link"]


async def test_eurlex_get_text_article_not_found_lists_articles():
    html = "<p>Article 1</p><p>Subject</p><p>Article 2</p><p>Scope</p>"
    c = EurLexClient(client=httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(200, text=html))))
    res = await c.get_text("32024R1689", article="50")
    assert res["found"] is False and res["available_articles"] == ["1", "2"]


async def test_server_module_registers_tools():
    from legal_compliance_mcp import server

    names = {t.name for t in await server.mcp.list_tools()}
    assert {"search_documentation", "retrieve_skill", "eurlex_lookup", "pisrs_get_text", "toolkit_status"} <= names
