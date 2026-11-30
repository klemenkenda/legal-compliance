"""HTML to plain text conversion and locating articles/annexes in legal texts."""

from __future__ import annotations

import re
from html.parser import HTMLParser

_BLOCK_TAGS = {
    "p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6",
    "table", "section", "article", "header", "footer", "dt", "dd", "hr",
}
_SKIP_TAGS = {"script", "style", "head", "noscript"}


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in _SKIP_TAGS:
            self._skip_depth += 1
        elif tag in _BLOCK_TAGS:
            self.parts.append("\n")
        elif tag in ("td", "th"):
            self.parts.append(" ")

    def handle_startendtag(self, tag: str, attrs) -> None:
        if tag in _BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in _SKIP_TAGS:
            self._skip_depth = max(0, self._skip_depth - 1)
        elif tag in _BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self._skip_depth:
            self.parts.append(data)


def html_to_text(html: str) -> str:
    """Convert (X)HTML to readable text, one block per line."""
    parser = _TextExtractor()
    parser.feed(html)
    parser.close()
    text = "".join(parser.parts).replace("\xa0", " ")
    lines = [re.sub(r"[ \t\r\f\v]+", " ", line).strip() for line in text.split("\n")]
    out: list[str] = []
    for line in lines:
        if line or (out and out[-1]):
            out.append(line)
    return "\n".join(out).strip()


def _norm_article(article: str) -> str:
    a = article.strip().lower()
    a = re.sub(r"^(article|art\.?|clen|člen)\s*", "", a)
    a = re.sub(r"\s*(člen|clen)$", "", a)
    return a.replace(" ", "").replace(".", "")


# "Article 2", "Article 57a"; Slovenian "2. člen", "57.a člen"
_ART_EN = re.compile(r"^Article\s+(\d+\s*[a-z]?)\s*$", re.IGNORECASE)
_ART_SL = re.compile(r"^(\d+\.?\s*[a-zčšž]?)\.?\s*člen\s*$", re.IGNORECASE)
_ANNEX = re.compile(r"^(ANNEX|PRILOGA)\s+([IVXLC]+|\d+)\s*$", re.IGNORECASE)


def _article_key(line: str) -> str | None:
    m = _ART_EN.match(line) or _ART_SL.match(line)
    if not m:
        return None
    return m.group(1).replace(" ", "").replace(".", "").lower()


def extract_article(text: str, article: str) -> str | None:
    """Return the text of one article (heading included), or None if not found.

    Works on `html_to_text` output of EUR-Lex ("Article N") and Slovenian
    ("N. člen", "N.a člen") documents. When the heading occurs several times
    (e.g. an amending act quoting replaced articles), the longest match wins.
    """
    wanted = _norm_article(article)
    lines = text.split("\n")
    candidates: list[str] = []
    i = 0
    while i < len(lines):
        if _article_key(lines[i]) == wanted:
            j = i + 1
            while j < len(lines) and _article_key(lines[j]) is None and not _ANNEX.match(lines[j]):
                j += 1
            candidates.append("\n".join(lines[i:j]).strip())
            i = j
        else:
            i += 1
    return max(candidates, key=len) if candidates else None


def extract_annex(text: str, annex: str) -> str | None:
    """Return the text of one annex ("III", "Annex III", "PRILOGA 1")."""
    wanted = re.sub(r"^(annex|priloga)\s*", "", annex.strip(), flags=re.IGNORECASE).upper()
    lines = text.split("\n")
    candidates: list[str] = []
    for idx, line in enumerate(lines):
        m = _ANNEX.match(line)
        if m and m.group(2).upper() == wanted:
            end = len(lines)
            for k in range(idx + 1, len(lines)):
                m2 = _ANNEX.match(lines[k])
                if m2 and m2.group(2).upper() != wanted:
                    end = k
                    break
            candidates.append("\n".join(lines[idx:end]).strip())
    return max(candidates, key=len) if candidates else None


def list_articles(text: str) -> list[str]:
    """Article numbers in document order (deduplicated)."""
    seen: list[str] = []
    for line in text.split("\n"):
        key = _article_key(line)
        if key and key not in seen:
            seen.append(key)
    return seen


def page_text(text: str, offset: int = 0, max_chars: int = 20000) -> dict:
    """Slice long text so a tool response stays within agent context limits."""
    offset = max(0, offset)
    chunk = text[offset: offset + max_chars]
    end = offset + len(chunk)
    return {
        "text": chunk,
        "offset": offset,
        "returned_chars": len(chunk),
        "total_chars": len(text),
        "next_offset": end if end < len(text) else None,
    }
