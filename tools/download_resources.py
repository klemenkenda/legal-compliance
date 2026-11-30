"""Download legal resources listed in tools/sources.json into resources/.

Usage (from the repository root):
    python tools/download_resources.py                 # everything
    python tools/download_resources.py eu_legislation  # one section
    python tools/download_resources.py --force         # re-download existing files

Source formats in sources.json:
    "celex:<CELEX>"  -> fetched as English PDF from the EU Publications Office (Cellar);
                        EUR-Lex itself blocks scripted downloads.
    "https://..."    -> fetched directly (PISRS file links, EC/EDPB/IP-RS/AKOS PDFs, ...)
    "page:https://..." -> web page; its main content column is saved as Markdown (.md)
                        with the source URL and retrieval date (used for AKOS FAQ/articles).

Writes resources/_download_log.json and resources/INDEX.md.
"""
import datetime
import html
import json
import pathlib
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

TOOLS = pathlib.Path(__file__).parent
ROOT = TOOLS.parent / "resources"
CELLAR = "https://publications.europa.eu/resource/celex/{}"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
# Cellar stores PDFs under different manifestation types depending on publication date.
PDF_MTYPES = ["pdf", "pdfa2a", "pdfa1a", "pdfa1b", "pdfx"]


def http_get(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def fetch_celex(celex):
    url = CELLAR.format(urllib.parse.quote(celex, safe=""))
    for mtype in PDF_MTYPES:
        try:
            listing = http_get(url, {"Accept": f"application/list;mtype={mtype}", "Accept-Language": "eng"})
        except urllib.error.HTTPError:
            continue
        links = re.findall(rb'href="([^"]+/DOC_\d+)"', listing)
        if links:
            return http_get(links[0].decode())
    raise ValueError(f"no English PDF manifestation found for CELEX {celex}")


def div_span(text, start):
    """End index of the <div> opening at `start`, matching nested <div>s."""
    depth = 0
    for m in re.finditer(r"<div\b|</div>", text[start:]):
        depth += 1 if m.group() == "<div" else -1
        if depth == 0:
            return start + m.end()
    return len(text)


def main_column(page):
    """Return the HTML of the main content column (Bootstrap col-*-8 inside <main>)."""
    main = page[page.find("<main") : page.find("</main>")] if "<main" in page else page
    start = re.search(r'<div class="col-(?:xl|lg)-8[^"]*"', main)
    return main[start.start() : div_span(main, start.start())] if start else main


def remove_divs(fragment, class_pattern):
    while m := re.search(rf'<div class="{class_pattern}[^"]*"', fragment):
        fragment = fragment[: m.start()] + fragment[div_span(fragment, m.start()) :]
    return fragment


def html_to_markdown(fragment, base_url):
    s = re.sub(r"<(script|style)[\s\S]*?</\1>", "", fragment)
    s = remove_divs(s, r"(?:thing social-icons|breadcrumbs|dropdown explore)")

    def link(m):
        href = urllib.parse.urljoin(base_url, html.unescape(m.group(1)))
        text = re.sub(r"<[^>]+>", "", m.group(2)).strip()
        return f"[{text}]({href})" if text and not href.startswith(("mailto:?", "javascript")) else text

    s = re.sub(r'<a[^>]+href="([^"]+)"[^>]*>([\s\S]*?)</a>', link, s)
    for n in range(1, 5):
        s = re.sub(rf"<h{n}[^>]*>([\s\S]*?)</h{n}>", lambda m, n=n: "\n\n" + "#" * (n + 1) + " " + m.group(1) + "\n\n", s)
    s = re.sub(r"<(strong|b)>([\s\S]*?)</\1>", r"**\2**", s)
    s = re.sub(r"<(em|i)>([\s\S]*?)</\1>", r"*\2*", s)
    s = re.sub(r"<li[^>]*>", "\n- ", s)
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = re.sub(r"</(p|div|ul|ol|table|tr|button)>", "\n\n", s)
    s = re.sub(r"</t[dh]>", " | ", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s).replace("\xa0", " ")
    s = "\n".join(re.sub(r"[ \t]+", " ", line).strip() for line in s.splitlines())
    return re.sub(r"\n{3,}", "\n\n", s).strip()


def fetch_page(url, title):
    page = http_get(url).decode("utf-8", "replace")
    body = html_to_markdown(main_column(page), url)
    header = f"# {title}\n\nSource: <{url}>  \nRetrieved: {datetime.date.today().isoformat()}\n\n---\n\n"
    return (header + body + "\n").encode("utf-8")


def fetch(src, title=""):
    if src.startswith("celex:"):
        return fetch_celex(src[len("celex:"):])
    if src.startswith("page:"):
        return fetch_page(src[len("page:"):], title)
    return http_get(src)


def main(args):
    force = "--force" in args
    sections = [a for a in args if not a.startswith("--")]
    manifest = json.loads((TOOLS / "sources.json").read_text(encoding="utf-8"))
    log_path = ROOT / "_download_log.json"
    log = {}
    if log_path.exists():
        old = json.loads(log_path.read_text(encoding="utf-8"))
        log = old if isinstance(old, dict) else {}

    for section, folders in manifest.items():
        if sections and section not in sections:
            continue
        for folder, docs in folders.items():
            for name, src, title in docs:
                rel = f"{section}/{folder}/{name}"
                dest = ROOT / rel
                if dest.exists() and not force:
                    status = "SKIP exists"
                else:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    try:
                        data = fetch(src, title)
                        if name.endswith(".pdf") and not data.startswith(b"%PDF"):
                            raise ValueError("response is not a PDF")
                        dest.write_bytes(data)
                        status = f"OK {len(data) // 1024} KB"
                    except Exception as e:
                        status = f"FAIL {e}"
                print(f"{status:<45} {rel}", flush=True)
                if status.startswith("SKIP"):
                    status = f"OK {dest.stat().st_size // 1024} KB"
                log[rel] = {"title": title, "source": src, "status": status}

    ROOT.mkdir(exist_ok=True)
    log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")
    write_index(manifest, log)


def source_url(src):
    if src.startswith("celex:"):
        celex = src[len("celex:"):]
        return f"https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:{urllib.parse.quote(celex, safe='')}"
    return src[len("page:"):] if src.startswith("page:") else src


def write_index(manifest, log):
    lines = [
        "# Legal resources index",
        "",
        "Generated by `tools/download_resources.py` from `tools/sources.json`. Do not edit by hand.",
        "",
        "Slovenian texts marked NPB are unofficial consolidated versions from PISRS; the authentic text is",
        "the publication in Uradni list RS. EU consolidated versions are likewise non-authentic.",
        "",
    ]
    for section, folders in manifest.items():
        lines += [f"## {section}", ""]
        for folder, docs in folders.items():
            lines += [f"### {folder}", "", "| File | Title | Source | Status |", "| --- | --- | --- | --- |"]
            for name, src, title in docs:
                rel = f"{section}/{folder}/{name}"
                status = log.get(rel, {}).get("status", "not downloaded")
                lines.append(f"| [{name}]({rel}) | {title} | [link]({source_url(src)}) | {status} |")
            lines.append("")
    (ROOT / "INDEX.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
