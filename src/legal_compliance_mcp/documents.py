"""Search and read the repository's source documents without network access."""

from __future__ import annotations

import json
import os
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote
from xml.etree import ElementTree
from zipfile import ZipFile

from pypdf import PdfReader

from .text import extract_annex, extract_article, list_articles, page_text

SNAPSHOT_NOTE = (
    "Repository snapshot, not a live validity check. The title/source identifies the saved "
    "version; retrieval date is unknown unless recorded in the document. Newer amendments "
    "may exist. Use online tools explicitly when current validity must be verified. "
    "Consolidated EU and Slovenian NPB texts are unofficial."
)
REPOSITORY = "https://github.com/klemenkenda/legal-compliance/blob/main/resources/"


def _fold(value: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", value.casefold())
                   if not unicodedata.combining(c))


@lru_cache(maxsize=16)
def _read_text(path: str, modified: int) -> str:
    p = Path(path)
    if p.suffix.lower() == ".pdf":
        return "\n".join(page.extract_text() or "" for page in PdfReader(p).pages)
    if p.suffix.lower() == ".docx":
        with ZipFile(p) as archive:
            root = ElementTree.fromstring(archive.read("word/document.xml"))
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        return "\n".join("".join(p.itertext()) for p in root.findall(".//w:p", ns))
    return p.read_text(encoding="utf-8")


class DocumentIndex:
    def __init__(self, root: Path | None = None) -> None:
        if root is None:
            override = os.environ.get("LEGAL_RESOURCES_DIR")
            candidates = ([Path(override)] if override else [
                Path(__file__).parent / "_resources",
                Path(__file__).resolve().parents[2] / "resources",
            ])
            root = next((p for p in candidates if (p / "_download_log.json").is_file()), None)
        self.root = root.resolve() if root else None
        self.entries: dict[str, dict] = {}
        if self.root and (self.root / "_download_log.json").is_file():
            manifest = json.loads((self.root / "_download_log.json").read_text(encoding="utf-8"))
            for relative, item in manifest.items():
                path = (self.root / relative).resolve()
                if not path.is_relative_to(self.root) or not path.is_file():
                    continue
                source = item["source"]
                celex = source[6:].upper() if source.lower().startswith("celex:") else None
                pisrs = re.search(r"\b(?:ZAKO|USTA|PRAV)\d+\b", item["title"])
                self.entries[relative] = {
                    "path": relative, "title": item["title"], "source": source,
                    "celex": celex, "pisrs_id": pisrs.group() if pisrs else None,
                    "language": "eng" if source.lower().startswith("celex:") else None,
                    "readable": path.suffix.lower() in {".pdf", ".docx", ".md", ".txt"},
                    "repository_link": REPOSITORY + quote(relative, safe="/"),
                    "official_link": ("https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:"
                                      + celex if celex else source.removeprefix("page:")),
                    "current_validity_verified": False,
                }

    def search(self, query: str, limit: int = 10) -> list[dict]:
        """Rank title, filename, source and identifier matches; no PDF scanning or HTTP."""
        words = re.findall(r"[\w]+", _fold(query))
        if not words:
            raise ValueError("query must not be empty")
        ranked = []
        for item in self.entries.values():
            haystack = _fold(" ".join(str(item[k] or "") for k in
                                      ("path", "title", "source", "celex", "pisrs_id")))
            hits = sum(word in haystack for word in words)
            if hits:
                ranked.append((hits / len(words), item))
        ranked.sort(key=lambda row: (-row[0], row[1]["path"]))
        return [item for _, item in ranked[:max(1, min(limit, 100))]]

    def find(self, identifier: str) -> dict | None:
        wanted = identifier.strip().removeprefix("resources/")
        if wanted in self.entries:
            return self.entries[wanted]
        wanted = wanted.upper().removeprefix("CELEX:")
        return next((item for item in self.entries.values()
                     if wanted in (item["celex"], item["pisrs_id"])), None)

    def read(self, identifier: str, article: str | None = None, annex: str | None = None,
             offset: int = 0, max_chars: int = 20000) -> dict:
        if article and annex:
            raise ValueError("Request either an article or an annex, not both")
        item = self.find(identifier)
        if item is None:
            return {"found": False, "note": "Document not bundled. Search the local index or use online tools."}
        result = {**item, "source_kind": "repository_snapshot", "note": SNAPSHOT_NOTE}
        if not item["readable"]:
            return {**result, "found": False, "note": "Image/archive: open repository_link to inspect it."}
        path = (self.root / item["path"]).resolve()
        if not path.is_relative_to(self.root):
            raise ValueError("Document path escapes resources directory")
        text = _read_text(str(path), path.stat().st_mtime_ns)
        if not text.strip():
            return {**result, "found": False, "note": "No extractable text; OCR or visual inspection needed."}
        if article or annex:
            part = extract_article(text, article) if article else extract_annex(text, annex)
            if part is None:
                return {**result, "found": False, "available_articles": list_articles(text),
                        "note": "Requested heading not found in PDF extraction. Read the full document using offset."}
            text = part
        return {**result, "found": True, "article": article, "annex": annex,
                **page_text(text, max(0, offset), max(1, min(max_chars, 50000)))}

    def lookup_celex(self, celex: str, language: str = "eng") -> dict | None:
        if language.casefold() not in {"eng", "en"}:
            return None
        item = self.find(celex)
        if not item or not item["celex"]:
            return None
        base = "3" + item["celex"][1:].split("-")[0]
        versions = sorted(e["celex"] for e in self.entries.values()
                          if e["celex"] and e["celex"].startswith("0" + base[1:] + "-"))
        return {**item, "found": True, "source_kind": "repository_snapshot", "in_force": None,
                "latest_consolidated_version": None,
                "bundled_consolidated_versions": versions,
                "latest_bundled_consolidated_version": versions[-1] if versions else None,
                "note": SNAPSHOT_NOTE}
