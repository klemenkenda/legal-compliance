import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"


def probe(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            head = r.read(5)
            return f"{r.status} {'PDF' if head == b'%PDF-' else r.headers.get('Content-Type')} {url}"
    except Exception as e:
        return f"ERR {e} {url}"


urls = [l.strip() for l in open(sys.argv[1], encoding="utf-8") if l.strip() and not l.startswith("#")]
with ThreadPoolExecutor(8) as ex:
    for line in ex.map(probe, urls):
        print(line, flush=True)
