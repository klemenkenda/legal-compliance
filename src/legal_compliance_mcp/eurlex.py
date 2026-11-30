"""EU law via the Publications Office CELLAR (public SPARQL endpoint + content negotiation).

eur-lex.europa.eu HTML pages sit behind a bot challenge (HTTP 202), so texts are
fetched from http://publications.europa.eu/resource/celex/{CELEX} instead.
"""

from __future__ import annotations

import re

import httpx

from . import USER_AGENT
from .text import extract_annex, extract_article, html_to_text, list_articles, page_text

SPARQL_ENDPOINT = "https://publications.europa.eu/webapi/rdf/sparql"
CELLAR_CELEX = "http://publications.europa.eu/resource/celex/{celex}"
EURLEX_URL = "https://eur-lex.europa.eu/legal-content/{lang}/TXT/?uri=CELEX:{celex}"
LANG_AUTH = "http://publications.europa.eu/resource/authority/language/{code}"

_PREFIX = (
    "PREFIX cdm: <http://publications.europa.eu/ontology/cdm#> "
    "PREFIX xsd: <http://www.w3.org/2001/XMLSchema#> "
)
_CELEX_RE = re.compile(r"^[0-9CE][0-9]{4}[A-Z]{1,2}[0-9]{4}[A-Z0-9()\-]*$")
_LANG_2 = {"ENG": "EN", "SLV": "SL", "DEU": "DE", "FRA": "FR", "ITA": "IT", "HRV": "HR"}


class EurLexError(RuntimeError):
    pass


def normalize_celex(celex: str) -> str:
    c = celex.strip().upper().removeprefix("CELEX:")
    if not _CELEX_RE.match(c):
        raise EurLexError(
            f"'{celex}' does not look like a CELEX number. Examples: 32024R1689 (AI Act), "
            "32016R0679 (GDPR), 02024R1689-20260727 (consolidated version)."
        )
    return c


def _lang(language: str) -> str:
    code = language.strip().upper()
    code = {"EN": "ENG", "SL": "SLV", "SI": "SLV", "DE": "DEU", "FR": "FRA"}.get(code, code)
    if not re.fullmatch(r"[A-Z]{3}", code):
        raise EurLexError("language must be an ISO 639 code such as 'eng' or 'slv'")
    return code


def eurlex_link(celex: str, language: str = "eng") -> str:
    return EURLEX_URL.format(lang=_LANG_2.get(_lang(language), "EN"), celex=celex)


class EurLexClient:
    def __init__(self, client: httpx.AsyncClient | None = None, timeout: float = 120.0) -> None:
        self._client = client or httpx.AsyncClient(
            timeout=timeout, follow_redirects=True, headers={"User-Agent": USER_AGENT}
        )

    async def aclose(self) -> None:
        await self._client.aclose()

    async def sparql(self, query: str) -> list[dict]:
        r = await self._client.post(
            SPARQL_ENDPOINT,
            data={"query": _PREFIX + query, "format": "application/sparql-results+json"},
            headers={"Accept": "application/sparql-results+json"},
        )
        if r.status_code != 200:
            raise EurLexError(f"CELLAR SPARQL returned HTTP {r.status_code}: {r.text[:300]}")
        rows = r.json()["results"]["bindings"]
        return [{k: v["value"] for k, v in row.items()} for row in rows]

    async def lookup(self, celex: str, language: str = "eng") -> dict:
        """Metadata, validity, amendments and consolidated versions of one act."""
        c = normalize_celex(celex)
        lang = _lang(language)
        base = c.split("-")[0]
        base_work = base if base[0] != "0" else "3" + base[1:]
        meta = await self.sparql(
            f'SELECT ?title ?date ?inforce ?eif ?eov WHERE {{ '
            f'?w cdm:resource_legal_id_celex "{c}"^^xsd:string . '
            f'OPTIONAL {{ ?e cdm:expression_belongs_to_work ?w ; cdm:expression_title ?title ; '
            f'cdm:expression_uses_language <{LANG_AUTH.format(code=lang)}> }} '
            f'OPTIONAL {{ ?w cdm:work_date_document ?date }} '
            f'OPTIONAL {{ ?w cdm:resource_legal_in-force ?inforce }} '
            f'OPTIONAL {{ ?w cdm:resource_legal_date_entry-into-force ?eif }} '
            f'OPTIONAL {{ ?w cdm:resource_legal_date_end-of-validity ?eov }} }}'
        )
        if not meta:
            return {"celex": c, "found": False, "note": "No CELLAR work with this CELEX number."}
        consolidated = await self.sparql(
            f'SELECT DISTINCT ?c WHERE {{ '
            f'?base cdm:resource_legal_id_celex "{base_work}"^^xsd:string . '
            f'?w cdm:act_consolidated_based_on_resource_legal ?base ; '
            f'cdm:resource_legal_id_celex ?c . }}'
        )
        amended_by = await self.sparql(
            f'SELECT DISTINCT ?c ?date ?title WHERE {{ '
            f'?t cdm:resource_legal_id_celex "{base_work}"^^xsd:string . '
            f'?a cdm:resource_legal_amends_resource_legal ?t ; cdm:resource_legal_id_celex ?c . '
            f'OPTIONAL {{ ?a cdm:work_date_document ?date }} '
            f'OPTIONAL {{ ?e cdm:expression_belongs_to_work ?a ; cdm:expression_title ?title ; '
            f'cdm:expression_uses_language <{LANG_AUTH.format(code=lang)}> }} }}'
        )
        first = meta[0]
        versions = sorted({row["c"] for row in consolidated})
        return {
            "celex": c,
            "found": True,
            "title": next((m["title"] for m in meta if m.get("title")), None),
            "date_of_document": first.get("date"),
            "in_force": {"1": True, "true": True, "0": False, "false": False}.get(first.get("inforce", ""), None),
            "entry_into_force": sorted({m["eif"] for m in meta if m.get("eif")}),
            "end_of_validity": first.get("eov"),
            "amended_by": sorted(
                ({"celex": a["c"], "date": a.get("date"), "title": a.get("title")} for a in amended_by),
                key=lambda a: a.get("date") or "",
            ),
            "consolidated_versions": versions,
            "latest_consolidated_version": versions[-1] if versions else None,
            "link": eurlex_link(c, lang),
            "source": "Publications Office CELLAR (SPARQL)",
            "note": (
                "Consolidated versions are documentation tools without legal effect; the "
                "authentic text is the one published in the Official Journal."
            ),
        }

    async def search(self, query: str, language: str = "eng", act_types: list[str] | None = None,
                     year_from: int | None = None, limit: int = 20) -> list[dict]:
        """Title search over regulations/directives/decisions (case-insensitive substring)."""
        lang = _lang(language)
        types = act_types or ["R", "L", "D"]
        type_filter = " || ".join(f'REGEX(STR(?c), "^3[0-9]{{4}}{t}[0-9]")' for t in types)
        year = f"FILTER(?date >= \"{year_from}-01-01\"^^xsd:date)" if year_from else ""
        words = [w for w in re.split(r"\s+", query.lower().strip()) if w]
        if not words:
            raise EurLexError("query must not be empty")
        word_filter = " && ".join(f'CONTAINS(LCASE(STR(?title)), "{w.replace(chr(34), "")}")' for w in words)
        rows = await self.sparql(
            f'SELECT DISTINCT ?c ?title ?date ?inforce WHERE {{ '
            f'?e cdm:expression_uses_language <{LANG_AUTH.format(code=lang)}> ; cdm:expression_title ?title ; '
            f'cdm:expression_belongs_to_work ?w . ?w cdm:resource_legal_id_celex ?c ; cdm:work_date_document ?date . '
            f'OPTIONAL {{ ?w cdm:resource_legal_in-force ?inforce }} '
            f'FILTER({type_filter}) FILTER({word_filter}) {year} }} ORDER BY DESC(?date) LIMIT {int(limit)}'
        )
        return [
            {"celex": r["c"], "title": r["title"], "date": r.get("date"),
             "in_force": r.get("inforce") in ("1", "true"), "link": eurlex_link(r["c"], lang)}
            for r in rows
        ]

    async def fetch_text(self, celex: str, language: str = "eng") -> str:
        c = normalize_celex(celex)
        r = await self._client.get(
            CELLAR_CELEX.format(celex=c),
            headers={"Accept": "application/xhtml+xml, text/html;q=0.9", "Accept-Language": _lang(language).lower()},
        )
        if r.status_code == 404:
            raise EurLexError(f"No {language} (X)HTML manifestation for {c} in CELLAR.")
        if r.status_code != 200:
            raise EurLexError(f"CELLAR returned HTTP {r.status_code} for {c}.")
        return html_to_text(r.text)

    async def get_text(self, celex: str, language: str = "eng", article: str | None = None,
                       annex: str | None = None, offset: int = 0, max_chars: int = 20000) -> dict:
        c = normalize_celex(celex)
        text = await self.fetch_text(c, language)
        result: dict = {"celex": c, "language": _lang(language).lower(), "link": eurlex_link(c, language)}
        if article:
            part = extract_article(text, article)
            if part is None:
                return {**result, "found": False,
                        "available_articles": list_articles(text)[:400],
                        "note": f"Article {article} not found in this text."}
            text = part
            result["article"] = article
        elif annex:
            part = extract_annex(text, annex)
            if part is None:
                return {**result, "found": False, "note": f"Annex {annex} not found in this text."}
            text = part
            result["annex"] = annex
        return {**result, "found": True, **page_text(text, offset, max_chars)}
