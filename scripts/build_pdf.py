#!/usr/bin/env python3
"""Render the PDF edition from the same content the website is built from.

  python scripts/build_pdf.py            -> dist/frozen-alive.pdf

Builds a single print HTML (title page, contents, all chapters in order, back matter),
prints it with headless Chrome, then rewrites the contents page with real page numbers
found by scanning the first pass, and prints again.

Interactive instruments cannot go in a PDF. Each one is replaced by a short note saying
what it does and where to run it, so a reader of the paper edition is told what they are
missing rather than meeting a blank space.
"""
from __future__ import annotations

import base64
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
DIST = os.path.join(ROOT, "dist")
NOPROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))

PRINT_CSS = """
@page { size: 170mm 244mm; margin: 20mm 18mm 18mm 18mm; }
html { font-size: 11.2pt; }
body { background:#fff; color:#111; font-family:"Source Serif 4",Georgia,serif; line-height:1.52; margin:0; }
.topbar,.sidenav,.pager-wrap,.table-tools,.page-toc,.theme-toggle,.skip,.chapter-claims,.page-foot { display:none !important; }
.shell { display:block; }
main { padding:0; }
.chapter { max-width:none; }
a { color:#143d50; text-decoration:none; }
a[href^="http"]::after { content:""; }
h1 { font-size:24pt; line-height:1.1; margin:0 0 6pt; letter-spacing:-.02em; }
h2 { font-size:14.5pt; margin:20pt 0 6pt; break-after:avoid; }
h3 { font-size:12pt; margin:14pt 0 4pt; break-after:avoid; }
p { margin:0 0 7pt; orphans:3; widows:3; }
.lede { font-size:12pt; color:#333; }
figure, table, .claim-box, .callout, .gen-figure, .pdf-note { break-inside:avoid; }
.gen-figure img { width:100%; max-height:118mm; object-fit:contain; }
figcaption { font-family:Inter,sans-serif; font-size:8.4pt; color:#555; margin-top:4pt; }
table { font-family:Inter,sans-serif; font-size:7.4pt; width:100%; border-collapse:collapse; }
thead th { background:#f0efec; border-bottom:1px solid #bbb; padding:3pt 4pt; text-align:left; position:static; }
tbody td { border-bottom:1px solid #e6e4df; padding:2.6pt 4pt; vertical-align:top; }
.table-scroll { overflow:visible; border:1px solid #ddd; border-radius:4pt; }
.data-table { break-inside:auto; }
.claim-box { border:1px solid #ccc; border-left:3px solid #666; border-radius:4pt; padding:7pt 9pt; margin:10pt 0; background:#fafaf8; box-shadow:none; }
.claim-claim { font-size:11pt; font-weight:600; }
.callout { background:#f7f6f3; border:1px solid #e0ded8; border-radius:4pt; padding:7pt 9pt; margin:10pt 0; font-size:10.2pt; }
.callout-title { font-family:Inter,sans-serif; font-size:7.4pt; letter-spacing:.09em; text-transform:uppercase; color:#666; margin:0 0 3pt; }
.badge { font-family:Inter,sans-serif; font-size:7pt; border:1px solid currentColor; border-radius:8pt; padding:0 4pt; }
.cite { font-family:Inter,sans-serif; font-size:8.4pt; color:#143d50; }
.claim-ref { font-family:"JetBrains Mono",monospace; font-size:7.6pt; border:1px solid currentColor; border-radius:3pt; padding:0 2pt; }
.bib-list { font-family:Inter,sans-serif; font-size:8.6pt; }
.bib-item { padding:5pt 0; break-inside:avoid; }
.counts { font-family:Inter,sans-serif; font-size:9.4pt; }
.card-grid { display:block; } .card { border:1px solid #ddd; border-radius:4pt; padding:7pt 9pt; margin:0 0 8pt; box-shadow:none; }
.hero h1 { font-size:30pt; } .hero .sub { font-size:13pt; font-family:Inter,sans-serif; color:#333; }
.pdf-note { border:1px dashed #b4b0a6; border-radius:4pt; padding:7pt 9pt; margin:10pt 0; background:#fcfbf8;
            font-family:Inter,sans-serif; font-size:9pt; color:#444; }
.pdf-note strong { color:#111; }
.part-page { break-before:page; text-align:center; padding-top:70mm; }
.part-page .pn { font-family:Inter,sans-serif; font-size:9pt; letter-spacing:.2em; text-transform:uppercase; color:#777; }
.part-page .pt { font-size:22pt; margin-top:6pt; }
.chapter-wrap { break-before:page; }
.chapter-number { font-family:Inter,sans-serif; font-size:8pt; letter-spacing:.14em; text-transform:uppercase; color:#2a6a80; margin:0 0 4pt; }
.kicker { font-family:Inter,sans-serif; font-size:8.6pt; color:#777; margin:0 0 4pt; }
.titlepage { text-align:center; padding-top:52mm; break-after:page; }
.titlepage h1 { font-size:40pt; letter-spacing:-.03em; margin-bottom:10pt; }
.titlepage .sub { font-size:13.5pt; color:#333; font-family:Inter,sans-serif; max-width:120mm; margin:0 auto 24pt; line-height:1.4; }
.titlepage .by { font-family:Inter,sans-serif; font-size:11pt; color:#222; }
.titlepage .meta { font-family:Inter,sans-serif; font-size:9pt; color:#777; margin-top:30mm; }
.toc-page { break-before:page; break-after:page; }
.toc-page h2 { margin-top:0; }
.toc-list { list-style:none; padding:0; font-family:Inter,sans-serif; font-size:10pt; }
.toc-list li { display:flex; align-items:baseline; gap:4pt; margin:3.4pt 0; }
.toc-list .tn { color:#777; min-width:12pt; font-variant-numeric:tabular-nums; }
.toc-list .tt { flex:0 1 auto; }
.toc-list .dots { flex:1 1 auto; border-bottom:1px dotted #bbb; transform:translateY(-3px); min-width:10pt; }
.toc-list .tp { color:#333; font-variant-numeric:tabular-nums; }
.pgmark { font-size:0.5pt; color:#fff; }
.toc-group { font-size:8pt; letter-spacing:.1em; text-transform:uppercase; color:#888; margin:12pt 0 4pt; font-weight:600; }
"""

PARTS = {
    "ch01-subarctic": ("Part I", "The animal"),
    "ch04-glucose": ("Part II", "The chemistry"),
    "ch08-organs": ("Part III", "Organ by organ"),
    "ch11-operating-room": ("Part IV", "Translation"),
    "ch14-virtual-lab": ("Part V", "The laboratory"),
    "evidence": ("Back matter", "Corpus, evidence and apparatus"),
}

LAB_NOTES = {
    "cell": "the cell and tissue water-transport simulator",
    "frog": "the whole-frog freezing and glucose simulator",
    "colligative": "the freezing-point and ice-fraction calculator",
    "cocktail": "the cryoprotectant mixture calculator",
    "benchmark": "the interactive table of preservation records",
    "api": "the live database console",
}


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def serve(port, directory):
    class H(SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=directory, **k)

        def log_message(self, *a):
            pass
    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def extract(slug):
    """Pull the article out of a built page and make it print-friendly."""
    html = open(os.path.join(SITE, f"{slug}.html"), encoding="utf-8").read()
    m = re.search(r'<article class="chapter">(.*?)</article>', html, re.S)
    if not m:
        return ""
    body = m.group(1)
    body = re.sub(r'<section class="chapter-claims">.*?</section>', "", body, flags=re.S)
    if slug in ("index", "book"):
        body = re.sub(r'<header class="chapter-head">.*?</header>', "", body, flags=re.S)

    def lab_note(mm):
        name = mm.group(1)
        label = LAB_NOTES.get(name, "an interactive instrument")
        return (f'<div class="pdf-note"><strong>Interactive instrument.</strong> At this point the '
                f'web edition carries {label}. It cannot be printed. Run it at '
                f'space.research.university/{slug}.html, or from the repository with '
                f'<code>python scripts/build.py</code> and a local server.</div>')
    body = re.sub(r'<section class="lab-embed" data-lab="([a-z_]+)">.*?</section>', lab_note, body, flags=re.S)
    body = re.sub(r'<div class="table-tools">.*?</div>', "", body, flags=re.S)
    body = re.sub(r'href="([a-z0-9\-]+)\.html#', r'href="#', body)
    body = re.sub(r'href="([a-z0-9\-]+)\.html"', r'href="#pg-\1"', body)
    return body


def build_html(page_numbers=None):
    info = json.load(open(os.path.join(SITE, "build-info.json")))
    order = info.get("book_pages", info["pages"])
    titles = {}
    numbers = {}
    for slug in order:
        h = open(os.path.join(SITE, f"{slug}.html"), encoding="utf-8").read()
        t = re.search(r"<title>(.*?) ·", h)
        titles[slug] = t.group(1) if t else slug
        n = re.search(r'<p class="chapter-number">(.*?)</p>', h)
        numbers[slug] = n.group(1) if n else ""

    toc_rows = []
    for slug in order:
        if slug in ("index", "book"):
            continue
        if slug in PARTS:
            toc_rows.append(f'<li class="toc-group">{PARTS[slug][0]} &middot; {PARTS[slug][1]}</li>')
        pg = (page_numbers or {}).get(slug, "")
        toc_rows.append(
            f'<li><span class="tn">{numbers[slug]}</span>'
            f'<span class="tt"><a href="#pg-{slug}">{titles[slug]}</a></span>'
            f'<span class="dots"></span><span class="tp">{pg}</span></li>')

    today = __import__("datetime").date.today().isoformat()
    parts = [f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>Frozen Alive</title>
<link rel="stylesheet" href="assets/css/book.css">
<link rel="stylesheet" href="assets/vendor/katex/katex.min.css">
<style>{PRINT_CSS}</style></head><body>
<div class="titlepage">
  <h1>Frozen Alive</h1>
  <p class="sub">The American wood frog, organ biostasis, and a virtual laboratory</p>
  <p class="by">Dr. Freedom Cheteni &middot; Waqas &ldquo;Qas&rdquo; Nasir</p>
  <p class="meta">research.university<br>space.research.university<br>Print edition, {today}</p>
</div>
<div class="toc-page"><h2>Contents</h2><ul class="toc-list">{"".join(toc_rows)}</ul></div>
<main>"""]

    for slug in order:
        if slug in PARTS:
            pn, pt = PARTS[slug]
            parts.append(f'<div class="part-page"><p class="pn">{pn}</p><h1 class="pt">{pt}</h1></div>')
        cls = "chapter-wrap" if slug not in ("index", "book") else ""
        mark = "FAMARK" + re.sub(r"[^a-z0-9]", "", slug)
        parts.append(f'<section class="{cls}" id="pg-{slug}">'
                     f'<span class="pgmark">{mark}</span>'
                     f'<article class="chapter">{extract(slug)}</article></section>')

    parts.append("""</main>
<script src="assets/vendor/katex/katex.min.js"></script>
<script src="assets/vendor/katex/contrib/auto-render.min.js"></script>
<script src="assets/js/math.js"></script>
</body></html>""")
    return "".join(parts)


def print_pdf(url, out_path, cdp_port):
    import websocket  # type: ignore
    for _ in range(80):
        try:
            tabs = json.load(NOPROXY.open(f"http://127.0.0.1:{cdp_port}/json", timeout=5))
            page = [t for t in tabs if t["type"] == "page"][0]
            ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=180)
            break
        except Exception:
            time.sleep(0.3)
    else:
        raise RuntimeError("chrome did not come up")

    state = {"id": 0}

    def send(method, **params):
        state["id"] += 1
        ws.send(json.dumps({"id": state["id"], "method": method, "params": params}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get("id") == state["id"]:
                if "error" in msg:
                    raise RuntimeError(msg["error"])
                return msg.get("result", {})

    send("Page.enable")
    send("Page.navigate", url=url)
    time.sleep(7)
    res = send("Page.printToPDF", transferMode="ReturnAsStream", printBackground=True, preferCSSPageSize=True,
               displayHeaderFooter=True, marginTop=0.8, marginBottom=0.7,
               headerTemplate="<div></div>",
               footerTemplate=('<div style="width:100%;font-size:8pt;color:#777;'
                               'font-family:Helvetica,sans-serif;padding:0 18mm;">'
                               '<span style="float:left">Frozen Alive</span>'
                               '<span style="float:right" class="pageNumber"></span></div>'))
    if res.get("data"):
        with open(out_path, "wb") as f:
            f.write(base64.b64decode(res["data"]))
    elif res.get("stream") is not None:
        handle = res["stream"]
        with open(out_path, "wb") as f:
            while True:
                chunk = send("IO.read", handle=handle, size=1 << 20)
                raw = chunk.get("data", "")
                if raw:
                    f.write(base64.b64decode(raw) if chunk.get("base64Encoded") else raw.encode("latin-1"))
                if chunk.get("eof"):
                    break
        send("IO.close", handle=handle)
    else:
        raise RuntimeError(f"printToPDF returned no data: {list(res)}")
    ws.close()
    return out_path


def find_page_numbers(pdf_path, slugs):
    """Find each section's first page by looking for its invisible marker token."""
    try:
        from pypdf import PdfReader
    except ImportError:
        return {}
    reader = PdfReader(pdf_path)
    marks = {("FAMARK" + re.sub(r"[^a-z0-9]", "", s)): s for s in slugs}
    found = {}
    for i, page in enumerate(reader.pages, start=1):
        try:
            text = re.sub(r"\s+", "", page.extract_text() or "")
        except Exception:  # noqa: BLE001
            continue
        for mark, slug in marks.items():
            if slug not in found and mark in text:
                found[slug] = i
    return found


def main():
    try:
        import websocket  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages",
                        "websocket-client"], check=True)
    if not os.path.exists(os.path.join(SITE, "build-info.json")):
        subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "build.py"), "--quiet"], check=True)
    os.makedirs(DIST, exist_ok=True)

    port = free_port()
    serve(port, SITE)
    dport = free_port()
    chrome = subprocess.Popen([
        "google-chrome", "--headless=new", f"--remote-debugging-port={dport}",
        "--no-sandbox", "--disable-gpu", "--remote-allow-origins=*",
        "--font-render-hinting=none", "--force-color-profile=srgb", "about:blank"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)
    out = os.path.join(DIST, "frozen-alive.pdf")
    try:
        tmp = os.path.join(SITE, "_print.html")
        open(tmp, "w", encoding="utf-8").write(build_html())
        print("pass 1: rendering...")
        print_pdf(f"http://127.0.0.1:{port}/_print.html", out, dport)
        info = json.load(open(os.path.join(SITE, "build-info.json")))
        pages = find_page_numbers(out, info["pages"])
        if pages:
            print(f"pass 2: found page numbers for {len(pages)} sections, re-rendering contents...")
            open(tmp, "w", encoding="utf-8").write(build_html(pages))
            print_pdf(f"http://127.0.0.1:{port}/_print.html", out, dport)
        os.remove(tmp)
    finally:
        chrome.terminate()

    size = os.path.getsize(out) / 1e6
    try:
        from pypdf import PdfReader
        n = len(PdfReader(out).pages)
        print(f"{out}: {n} pages, {size:.1f} MB")
    except ImportError:
        print(f"{out}: {size:.1f} MB")


if __name__ == "__main__":
    main()
