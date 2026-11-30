"""List the downloadable documents on European Commission library pages.

Prints, for every "Download" link on the given pages: the document label,
the language (from the file name or label), the file name and the redirection URL.
Use it to pick English document URLs for sources.json.

Usage:
    python resolve_ec_downloads.py <page-url> [<page-url> ...]
"""
import html
import re
import sys
import time
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36"}


def get(url, method="GET"):
    req = urllib.request.Request(url, headers=UA, method=method)
    for attempt in range(4):
        try:
            return urllib.request.urlopen(req, timeout=60)
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 3:
                raise
            time.sleep(10 * (attempt + 1))


def downloads(page):
    text = get(page).read().decode("utf-8", "replace")
    section = text[text.find(">Downloads<") :] if ">Downloads<" in text else text
    items = []
    # Each download block: <label/title ...> ... href=".../redirection/document/<id>"
    for m in re.finditer(r'href="(https://ec\.europa\.eu/newsroom/[^"]+/redirection/document/\d+)"', section):
        chunk = section[max(0, m.start() - 1500) : m.start()]
        chunk = chunk[: chunk.rfind("<")]
        before = re.sub(r"<[^>]+>", "\n", chunk)
        lines = [html.unescape(l).strip() for l in before.split("\n") if l.strip() and l.strip() not in ("Download", "&nbsp;")]
        label = lines[-1] if lines else ""
        items.append((label, m.group(1)))
    return items


def filename(url):
    try:
        r = get(url, "HEAD")
        cd = r.headers.get("Content-Disposition", "")
        m = re.search(r'filename\*?=(?:UTF-8\'\')?"?([^";]+)', cd)
        return (m.group(1) if m else r.geturl().rsplit("/", 1)[-1]), r.headers.get("Content-Type", "")
    except Exception as e:
        return f"ERR {e}", ""


if __name__ == "__main__":
    for page in sys.argv[1:]:
        print("==", page)
        for label, url in downloads(page):
            name, ctype = filename(url)
            print(f"   {url.rsplit('/', 1)[-1]} | {name} | {label[:80]}")
            time.sleep(0.5)
