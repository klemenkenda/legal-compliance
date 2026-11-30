"""Client for the PISRS developer API (https://pisrs.si/extapi, spec in spec/pisrs-openapi.json).

* Every endpoint except /sifranti needs an API key sent as the `X-API-Key` header.
  Without it the API answers HTTP 498 "Za dostop do vsebine je potrebno podati API žeton!".
* Keys are issued by Služba Vlade RS za zakonodajo after a request via
  POST /api-access/request-access (form fields: email, organizacija).
* Identifier filters (mopedID, EVA, SOP, EPA) are exact match. There is no title search,
  so `find_acts` downloads the `/seznam` list of a collection and filters it locally.
* Data is refreshed once a day (normally by 07:00); page size is capped at 1000.
"""

from __future__ import annotations

import json
import os
import re
import time
import unicodedata
from pathlib import Path

import httpx

from . import USER_AGENT
from .text import extract_article, html_to_text, list_articles, page_text

BASE_URL = os.environ.get("PISRS_BASE_URL", "https://pisrs.si/extapi")
WEB_ACT = "https://pisrs.si/pregledPredpisa?id={moped_id}"
WEB_NPB = "https://pisrs.si/pregledNpb?idPredpisa={moped_id}&idPredpisaChng={change_id}"
SWAGGER = "https://pisrs.si/swagger"

STATE_COLLECTIONS = {
    "register-predpisov": "Register predpisov (valid regulations)",
    "predpisi-v-pripravi": "Predpisi v pripravi (in preparation / adopted but not yet valid)",
    "neveljavni-predpisi": "Neveljavni predpisi (no longer valid or never adopted)",
    "obsoletni-in-konzumirani-predpisi": "Obsoletni in konzumirani predpisi (formally valid, no longer applied)",
    "splosni-akti-za-izvrsevanje-javnih-pooblastil": "Splošni akti za izvrševanje javnih pooblastil",
    "drugi-splosni-in-posamicni-akti": "Drugi splošni in posamični akti",
    "evidenca-normodajalcev": "Evidenca normodajalcev",
}
LOCAL_COLLECTIONS = {
    "akt-ls/veljavni-akti": "Valid acts of local communities",
    "akt-ls/akti-v-pripravi": "Local acts in preparation",
    "akt-ls/neveljavni-akti": "Invalid local acts",
}
CACHE_TTL_SECONDS = 12 * 3600

NO_KEY_MESSAGE = (
    "PISRS API key missing: set the PISRS_API_KEY environment variable for the MCP server. "
    "Request a key (free, issued by Služba Vlade RS za zakonodajo) at "
    f"{SWAGGER} -> 'Zahtevek za dostop' -> POST /api-access/request-access with your e-mail and "
    "organisation; the key arrives by e-mail. Until then, link the user to the public pages, e.g. "
    + WEB_ACT.format(moped_id="ZAKO7959")
    + " (ZVOP-2), and say that the content was not retrieved."
)


class PisrsError(RuntimeError):
    pass


def _fold(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(ch for ch in s if not unicodedata.combining(ch))


def _cache_dir() -> Path:
    root = os.environ.get("LEGAL_MCP_CACHE_DIR") or os.environ.get("LOCALAPPDATA") or os.path.join(
        os.path.expanduser("~"), ".cache"
    )
    return Path(root) / "legal-compliance-mcp"


def act_links(item: dict) -> dict:
    moped = item.get("mopedId") or item.get("mopedID") or item.get("mopedPlusId")
    return {"web": WEB_ACT.format(moped_id=moped)} if moped else {}


class PisrsClient:
    def __init__(self, api_key: str | None = None, client: httpx.AsyncClient | None = None,
                 timeout: float = 60.0, cache_dir: Path | None = None) -> None:
        self.api_key = api_key if api_key is not None else os.environ.get("PISRS_API_KEY", "").strip()
        self._client = client or httpx.AsyncClient(
            timeout=timeout, follow_redirects=True, headers={"User-Agent": USER_AGENT}
        )
        self._cache_dir = cache_dir or _cache_dir()
        self._memory: dict[str, tuple[float, list]] = {}

    async def aclose(self) -> None:
        await self._client.aclose()

    @property
    def has_key(self) -> bool:
        return bool(self.api_key)

    async def _get(self, path: str, params: dict | None = None, *, auth: bool = True,
                   expect_json: bool = True):
        if auth and not self.api_key:
            raise PisrsError(NO_KEY_MESSAGE)
        headers = {"X-API-Key": self.api_key} if auth else {}
        clean = {k: v for k, v in (params or {}).items() if v not in (None, "", [])}
        r = await self._client.get(f"{BASE_URL}{path}", params=clean, headers=headers)
        if r.status_code == 498:
            raise PisrsError(f"PISRS rejected the API key (HTTP 498: {r.text[:200]}). " + NO_KEY_MESSAGE)
        if r.status_code != 200:
            raise PisrsError(f"PISRS {path} returned HTTP {r.status_code}: {r.text[:300]}")
        if not expect_json:
            return r.text
        data = r.json()
        if isinstance(data, dict) and data.get("error"):
            raise PisrsError(f"PISRS {path} error: {data['error']}")
        return data

    # -- code lists (public) ---------------------------------------------------
    async def code_lists(self, list_id: int | None = None) -> dict:
        path = "/sifranti" if list_id is None else f"/sifranti/{list_id}"
        return await self._get(path, auth=False)

    # -- collections -----------------------------------------------------------
    @staticmethod
    def _collection_path(collection: str) -> str:
        if collection in STATE_COLLECTIONS:
            return f"/predpis/{collection}"
        if collection in LOCAL_COLLECTIONS:
            return f"/{collection}"
        raise PisrsError(
            f"Unknown collection '{collection}'. Use one of: "
            + ", ".join([*STATE_COLLECTIONS, *LOCAL_COLLECTIONS])
        )

    async def query(self, collection: str = "register-predpisov", **filters) -> dict:
        """Filtered query of a collection (exact-match identifiers, code-list ids, date ranges)."""
        data = await self._get(self._collection_path(collection), filters)
        for item in data.get("data") or []:
            item["links"] = act_links(item)
        return data

    async def act_list(self, collection: str = "register-predpisov") -> list[dict]:
        """Full list (id, naziv, mopedId, eva, epa, sop) of a collection, cached for 12 h."""
        path = self._collection_path(collection) + "/seznam"
        cached = self._memory.get(path)
        if cached and time.time() - cached[0] < CACHE_TTL_SECONDS:
            return cached[1]
        cache_file = self._cache_dir / (re.sub(r"[^a-z0-9]+", "_", path.lower()).strip("_") + ".json")
        if cache_file.exists() and time.time() - cache_file.stat().st_mtime < CACHE_TTL_SECONDS:
            items = json.loads(cache_file.read_text(encoding="utf-8"))
        else:
            items = await self._get(path)
            try:
                cache_file.parent.mkdir(parents=True, exist_ok=True)
                cache_file.write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
            except OSError:
                pass
        self._memory[path] = (time.time(), items)
        return items

    async def find_acts(self, query: str, collections: list[str] | None = None, limit: int = 20) -> dict:
        """Title/abbreviation search across collections. All words must match (diacritics-insensitive)."""
        words = [w for w in re.split(r"\s+", _fold(query).strip()) if w]
        if not words:
            raise PisrsError("query must not be empty")
        searched = collections or ["register-predpisov", "predpisi-v-pripravi", "neveljavni-predpisi"]
        hits: list[dict] = []
        for col in searched:
            for item in await self.act_list(col):
                title = _fold(item.get("naziv") or "")
                ids = _fold(" ".join(str(item.get(k) or "") for k in ("mopedId", "mopedPlusId", "eva", "epa", "sop", "eda")))
                if all(w in title or w in ids for w in words):
                    abbrev = re.search(r"\(([^()]+)\)\s*$", item.get("naziv") or "")
                    exact = bool(abbrev and _fold(abbrev.group(1)) == _fold(query).strip())
                    hits.append({**item, "collection": col, "exact_abbreviation_match": exact,
                                 "links": act_links(item)})
        hits.sort(key=lambda h: (not h["exact_abbreviation_match"], len(h.get("naziv") or "")))
        return {"query": query, "collections_searched": searched, "total_hits": len(hits),
                "results": hits[:limit]}

    async def get_act(self, moped_id: str, collection: str | None = None) -> dict:
        """Full metadata of one act by mopedID, trying the likely collections in order."""
        order = [collection] if collection else [
            "register-predpisov", "predpisi-v-pripravi", "neveljavni-predpisi",
            "obsoletni-in-konzumirani-predpisi", "drugi-splosni-in-posamicni-akti",
            "splosni-akti-za-izvrsevanje-javnih-pooblastil",
        ]
        tried = []
        for col in order:
            tried.append(col)
            data = await self.query(col, mopedID=moped_id, pageSize=1)
            items = data.get("data") or []
            if items:
                return {"collection": col, "act": items[0], "links": act_links(items[0])}
        return {"found": False, "moped_id": moped_id, "collections_searched": tried}

    async def consolidated_texts(self, eva: str | None = None, sop: str | None = None,
                                 epa: str | None = None, local: bool = False) -> dict:
        """Unofficial consolidated texts (NPB). Results carry the `id` used by get_text."""
        if not any((eva, sop, epa)):
            raise PisrsError("Give at least one of eva, sop, epa (take them from get_act).")
        path = "/npb-ls" if local else "/npb"
        params = {"sop": sop} if local else {"eva": eva, "sop": sop, "epa": epa}
        return await self._get(path, {**params, "pageSize": 100})

    async def get_text(self, id_zbirka_element: int, article: str | None = None,
                       offset: int = 0, max_chars: int = 20000) -> dict:
        html = await self._get(f"/besedilo/{int(id_zbirka_element)}", expect_json=False)
        text = html_to_text(html)
        result: dict = {"id": id_zbirka_element, "source": "PISRS /besedilo (NPB, unofficial consolidated text)"}
        if article:
            part = extract_article(text, article)
            if part is None:
                return {**result, "found": False, "available_articles": list_articles(text)[:400]}
            text = part
            result["article"] = article
        return {**result, "found": True, **page_text(text, offset, max_chars)}

    async def eu_acts(self, celex: str | None = None, **filters) -> dict:
        """PISRS register of EU acts implemented/transposed by Slovenia (links to SI acts)."""
        return await self._get("/predpis-eu", {"celex": celex, **filters})
