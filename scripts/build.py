#!/usr/bin/env python3
"""Build the static site for space.research.university.

  python scripts/build.py            build into site/
  python scripts/build.py --pdf      also render the PDF edition (needs Chrome)

Content lives in content/*.md with YAML front matter. The markdown dialect adds:

  [@P19]                  citation -> bibliography link (also [@P19; @P22])
  [#C01]                  claim reference -> evidence-ledger link with its grade
  {{table: literature}}   render a data file as a sortable table
  {{lab: cell}}           embed a lab instrument
  {{figure: ice_curve}}   embed a generated figure
  {{claim-box: C01}}      pull a claim in full, with its grade and cautions
  {{counts}}              corpus counts, computed at build time

Everything is a plain file. No build-time network access.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

CONTENT = os.path.join(ROOT, "content")
DATA = os.path.join(ROOT, "data")
SRC = os.path.join(ROOT, "site_src")
OUT = os.path.join(ROOT, "site")

import markdown  # noqa: E402
from markdown.extensions.toc import TocExtension  # noqa: E402

SITE = {
    "title": "Frozen Alive",
    "subtitle": "The American Wood Frog, Organ Biostasis, and a Virtual Laboratory",
    "domain": "space.research.university",
    "authors": ["Dr. Freedom Cheteni", "Waqas “Qas” Nasir"],
    "org": "research.university · The VR School Corporation",
    # Where researchers propose papers, corrections and challenges. Change here if the
    # repository lives somewhere else.
    "repo": "https://github.com/DearMrFree/frozen-alive-lab",
}


# --------------------------------------------------------------------------- data
def load_data() -> dict:
    d = {}
    for fn in sorted(os.listdir(DATA)):
        if fn.endswith(".json"):
            with open(os.path.join(DATA, fn), encoding="utf-8") as f:
                d[fn[:-5]] = json.load(f)
    return d


def index_by_id(coll) -> dict:
    return {it["id"]: it for it in coll.get("items", []) if "id" in it}


# --------------------------------------------------------------------------- front matter
def parse_front_matter(text: str):
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    raw, body = text[3:end], text[end + 4:]
    meta = {}
    key = None
    for line in raw.splitlines():
        if not line.strip():
            continue
        if re.match(r"^\s+-\s", line) and key:
            meta.setdefault(key, [])
            if isinstance(meta[key], list):
                meta[key].append(line.strip()[2:].strip().strip('"\''))
            continue
        m = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if val == "":
                meta[key] = []
            else:
                v = val.strip('"\'')
                if v.lower() in ("true", "false"):
                    v = v.lower() == "true"
                elif re.fullmatch(r"-?\d+", v):
                    v = int(v)
                meta[key] = v
    return meta, body.lstrip("\n")


# --------------------------------------------------------------------------- renderers
GRADE_LABEL = {
    "established": "Established",
    "supported": "Supported",
    "contested": "Contested",
    "unverified": "Unverified",
    "open": "Open question",
}


def esc(s) -> str:
    return html.escape(str(s if s is not None else ""), quote=True)


def md_inline(s: str) -> str:
    """Render the small amount of markdown that appears inside data cells."""
    s = esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*([^*]+)\*(?![\w*])", r"<em>\1</em>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^\s)]+)\)", r'<a href="\2" rel="noopener">\1</a>', s)
    s = re.sub(r"(?<![\"'=>])(https?://[^\s<,;)\"]+)", r'<a href="\1" rel="noopener">\1</a>', s)
    return s


TABLE_SPECS = {
    "literature": dict(
        data="literature", title="Literature",
        cols=[("id", "ID"), ("short", "Study"), ("title", "Title"), ("venue", "Venue"),
              ("finding", "What it found (as checked)"), ("chapters", "Ch."), ("verified", "Status")],
        link=("link", "id"), search=True),
    "labs": dict(
        data="labs", title="Labs, institutes and companies",
        cols=[("id", "ID"), ("name", "Group"), ("leads", "Lead(s)"), ("institution", "Institution"),
              ("location", "Location"), ("focus", "Focus"), ("chapters", "Ch."), ("status", "Status")],
        search=True),
    "claims": dict(
        data="claims", title="Evidence ledger",
        cols=[("id", "ID"), ("grade", "Grade"), ("claim", "Claim"), ("detail", "Detail"),
              ("refs", "Sources"), ("chapter", "Ch."), ("caution", "Caution")],
        badge="grade", search=True),
    "studies": dict(
        data="studies", title="Research programme",
        cols=[("id", "ID"), ("phase", "Phase"), ("title", "Study"), ("question", "Question"),
              ("gap", "Closes"), ("cost", "Cost"), ("duration", "Duration")],
        search=True),
    "vl_inputs": dict(
        data="vl_inputs", title="Virtual-lab inputs",
        cols=[("id", "ID"), ("parameter", "Parameter or dataset"), ("value", "Value"), ("units", "Units"),
              ("system", "System and conditions"), ("model_use", "Used for"), ("source", "Source"), ("verified", "Status")],
        search=True),
    "errata": dict(
        data="errata", title="Corrections",
        cols=[("id", "ID"), ("where", "Where"), ("says", "What it said"), ("source_says", "What the source says"),
              ("source", "Source"), ("severity", "Severity"), ("fix", "Fix")],
        search=True),
    "federal_projects": dict(
        data="federal_projects", title="US federal projects",
        cols=[("agency", "Agency and mechanism"), ("award", "Award"), ("title", "Title"), ("pis", "PI(s)"),
              ("start", "Start"), ("end", "End"), ("amount", "Amount"), ("status", "Status")],
        link=("source", "award"), search=True),
    "funding_programs": dict(
        data="funding_programs", title="Funding programmes",
        cols=[("program", "Programme"), ("agency", "Agency"), ("focus", "Focus"), ("size", "Size"),
              ("status", "Status"), ("relevance", "Relevance")],
        link=("url", "program"), search=True),
    "space_track": dict(
        data="space_track", title="Space track",
        cols=[("id", "ID"), ("item", "Item"), ("who", "Who and where"), ("year", "Year"),
              ("what", "What it is"), ("relevance", "Relevance here"), ("verified", "Status")],
        link=("source", "item"), search=True),
    "citizen_science": dict(
        data="citizen_science", title="Citizen-science programmes",
        cols=[("program", "Programme"), ("run_by", "Run by"), ("region", "Region"),
              ("volunteers_do", "What volunteers do"), ("relevance", "Wood frog relevance"), ("status", "Status")],
        link=("url", "program"), search=True),
    "datasets": dict(
        data="datasets", title="Databases and datasets",
        cols=[("resource", "Resource"), ("identifier", "Identifier"), ("holds", "What it holds"),
              ("access", "Access"), ("verified", "Status"), ("note", "Note")],
        search=True),
    "benchmarks": dict(
        data="benchmarks", title="Preservation records",
        cols=[("label", "Record"), ("system", "System"), ("method", "Method"), ("temp_c", "Temp (°C)"),
              ("hours", "Hours"), ("outcome", "What was actually shown"), ("ref", "Source")],
        search=True),
    "contacts": dict(
        data="contacts", title="Principal investigators",
        cols=[("id", "ID"), ("lead", "Lead(s)"), ("title_unit", "Title and unit"), ("institution", "Institution"),
              ("email", "Contact route"), ("status", "Status"), ("contact_source", "Where this came from")],
        search=True, obfuscate=["email"]),
    "stanford_directory": dict(
        data="stanford_directory", title="Stanford collaborators proposed",
        cols=[("id", "ID"), ("name", "Name"), ("role", "Role"), ("alignment", "Why"), ("wave", "Wave")],
        search=True),
}


def obfuscate_email(s: str) -> str:
    def rep(m):
        return f"{m.group(1)}&#8203;<span class=at>&#64;</span>&#8203;{m.group(2)}"
    return re.sub(r"([A-Za-z0-9._%+-]+)@([A-Za-z0-9.-]+\.[A-Za-z]{2,})", rep, s)


def render_table(name: str, data: dict) -> str:
    spec = TABLE_SPECS.get(name)
    if not spec:
        return f'<p class="build-error">No table spec for <code>{esc(name)}</code>.</p>'
    coll = data.get(spec["data"], {})
    items = coll.get("items", [])
    meta = coll.get("meta", {})
    link_field, link_on = spec.get("link", (None, None))
    tid = f"tbl-{name}"
    head = "".join(f"<th scope=col>{esc(lbl)}</th>" for _, lbl in spec["cols"])
    rows = []
    for it in items:
        tds = []
        for key, _ in spec["cols"]:
            v = it.get(key, "")
            if isinstance(v, list):
                v = ", ".join(str(x) for x in v)
            if v is None or v == "":
                cell = '<span class="muted">&mdash;</span>'
            elif spec.get("badge") == key:
                cell = f'<span class="badge g-{esc(v)}">{esc(GRADE_LABEL.get(v, v))}</span>'
            elif key in spec.get("obfuscate", []):
                cell = obfuscate_email(md_inline(v))
            elif key == "refs" or (key in ("ref", "source") and re.fullmatch(r"[PSF]\d+", str(v) or "")):
                parts = [p.strip() for p in (v.split(",") if isinstance(v, str) else [v]) if str(p).strip()]
                cell = ", ".join(f'<a href="bibliography.html#{esc(p)}">{esc(p)}</a>'
                                 if str(p).startswith("P") else esc(p) for p in parts)
            else:
                cell = md_inline(v)
            if link_field and key == link_on and it.get(link_field):
                cell = f'<a href="{esc(it[link_field])}" rel="noopener">{cell}</a>'
            tds.append(f"<td>{cell}</td>")
        rows.append("<tr>" + "".join(tds) + "</tr>")
    note = f'<p class="table-note">{md_inline(meta.get("note", ""))}</p>' if meta.get("note") else ""
    search = ""
    if spec.get("search"):
        search = (f'<div class="table-tools"><input type="search" class="tbl-filter" data-for="{tid}" '
                  f'placeholder="Filter {len(items)} rows…" aria-label="Filter table"> '
                  f'<span class="tbl-count" data-for="{tid}"></span>'
                  f'<a class="dl" href="data/{spec["data"]}.json" download>JSON</a></div>')
    return (f'<figure class="data-table" id="{tid}-wrap">'
            f'<figcaption><strong>{esc(spec["title"])}</strong> '
            f'<span class="muted">{len(items)} records</span></figcaption>'
            f"{note}{search}"
            f'<div class="table-scroll"><table id="{tid}" class="sortable"><thead><tr>{head}</tr></thead>'
            f"<tbody>{''.join(rows)}</tbody></table></div></figure>")


def render_claim_box(cid: str, data: dict) -> str:
    c = index_by_id(data.get("claims", {})).get(cid)
    if not c:
        return f'<p class="build-error">Unknown claim {esc(cid)}.</p>'
    refs = " ".join(f'<a href="bibliography.html#{esc(r)}">{esc(r)}</a>' if r.startswith("P") else esc(r)
                    for r in c.get("refs", []))
    caution = (f'<p class="claim-caution"><strong>Caution.</strong> {md_inline(c["caution"])}</p>'
               if c.get("caution") else "")
    return (f'<aside class="claim-box g-{esc(c["grade"])}" id="{esc(cid)}">'
            f'<div class="claim-head"><span class="badge g-{esc(c["grade"])}">{esc(GRADE_LABEL[c["grade"]])}</span>'
            f'<a class="claim-id" href="evidence.html#{esc(cid)}">{esc(cid)}</a></div>'
            f'<p class="claim-claim">{md_inline(c["claim"])}</p>'
            f'<p class="claim-detail">{md_inline(c.get("detail", ""))}</p>'
            f"{caution}"
            f'<p class="claim-refs">{refs or "<span class=muted>no primary source</span>"}</p></aside>')


LAB_SPECS = {
    "cell": dict(title="Cell and tissue water transport",
                 note="Mazur transport with Arrhenius-temperature permeability, Krogh tissue geometry. "
                      "Wood frog liver parameters are measured (V01–V06); everything labelled an assumption is one."),
    "frog": dict(title="Whole-frog freezing and glucose mobilisation",
                 note="Calibrated to the 1986 glucose time course (V09, V10). Masses and water contents are assumptions."),
    "colligative": dict(title="Freezing point and ice fraction",
                        note="Ideal-solution arithmetic. Above about 1 osmol/kg real solutions deviate and the panel says so."),
    "benchmark": dict(title="Preservation records",
                      note="What each published protocol actually demonstrated, side by side with the frog."),
    "cocktail": dict(title="Cryoprotectant mixture",
                     note="Osmolality, melting point and ice fraction for a mixture you specify."),
    "api": dict(title="Live database console",
                note="Calls public APIs directly from your browser. Nothing is proxied through this site."),
}


def render_lab(name: str) -> str:
    spec = LAB_SPECS.get(name)
    if not spec:
        return f'<p class="build-error">No lab instrument named <code>{esc(name)}</code>.</p>'
    return (f'<section class="lab-embed" data-lab="{esc(name)}">'
            f'<header class="lab-embed-head"><h4>{esc(spec["title"])}</h4>'
            f'<p class="lab-note">{md_inline(spec["note"])}</p></header>'
            f'<div class="lab-mount" id="lab-{esc(name)}">'
            f'<noscript><p class="muted">This instrument needs JavaScript. The equations and the '
            f'parameters behind it are in the chapter text and in <code>labcore/</code>.</p></noscript>'
            f"</div></section>")


import lab_pages  # noqa: E402
lab_pages.H = sys.modules[__name__]


def render_counts(data: dict) -> str:
    claims = data.get("claims", {}).get("items", [])
    by = {}
    for c in claims:
        by[c["grade"]] = by.get(c["grade"], 0) + 1
    rows = [
        ("Studies in the literature corpus", len(data.get("literature", {}).get("items", []))),
        ("Labs, institutes and companies", len(data.get("labs", {}).get("items", []))),
        ("Graded claims", len(claims)),
        ("— established", by.get("established", 0)),
        ("— supported", by.get("supported", 0)),
        ("— contested", by.get("contested", 0)),
        ("— unverified, not to be printed as fact", by.get("unverified", 0)),
        ("— open questions", by.get("open", 0)),
        ("Measured parameters and datasets for the lab", len(data.get("vl_inputs", {}).get("items", []))),
        ("Corrections to earlier materials", len(data.get("errata", {}).get("items", []))),
        ("US federal projects tracked", len(data.get("federal_projects", {}).get("items", []))),
        ("Space-track items", len(data.get("space_track", {}).get("items", []))),
        ("Citizen-science programmes", len(data.get("citizen_science", {}).get("items", []))),
        ("Studies in the research programme", len(data.get("studies", {}).get("items", []))),
    ]
    body = "".join(f"<tr><th scope=row>{esc(k)}</th><td>{v}</td></tr>" for k, v in rows)
    return f'<table class="counts"><tbody>{body}</tbody></table>'


def preprocess(body: str, data: dict, page: dict) -> str:
    """Expand the custom directives before markdown runs."""
    lit = index_by_id(data.get("literature", {}))
    claims = index_by_id(data.get("claims", {}))
    space = index_by_id(data.get("space_track", {}))
    fed = index_by_id(data.get("federal_projects", {}))
    csci = index_by_id(data.get("citizen_science", {}))
    dsets = index_by_id(data.get("datasets", {}))
    labs = index_by_id(data.get("labs", {}))

    def resolve(k):
        """Return (label, href, title) for a citation key from any corpus collection."""
        if k in lit:
            it = lit[k]
            return it["short"], f"bibliography.html#{k}", it["title"]
        if k in space:
            it = space[k]
            yr = f' {it["year"]}' if it.get("year") else ""
            return f'{it["who"].split(";")[0].strip()}{yr}', f"corpus.html#space", it["item"]
        if k in fed:
            it = fed[k]
            return it["award"] or it["agency"], "corpus.html#federal", it["title"]
        if k in csci:
            it = csci[k]
            return it["program"], "citizen-science.html", it.get("run_by", "")
        if k in dsets:
            it = dsets[k]
            return it["resource"], f"corpus.html#datasets", it.get("identifier", "")
        if k in labs:
            it = labs[k]
            return it["name"], f"people.html#field", it.get("institution", "")
        return None

    def cite(m):
        keys = [k.strip().lstrip("@") for k in m.group(1).split(";")]
        out = []
        for k in keys:
            r = resolve(k)
            label, href, title = r if r else (k, "corpus.html", "not in corpus")
            cls = "cite" if r else "cite missing"
            out.append(f'<a class="{cls}" href="{href}" title="{esc(title)}">{esc(label)}</a>')
            page.setdefault("cited", []).append(k)
        return "(" + "; ".join(out) + ")"

    def claimref(m):
        k = m.group(1)
        c = claims.get(k)
        if not c:
            return f'<span class="build-error">[{esc(k)}?]</span>'
        page.setdefault("claims", []).append(k)
        return (f'<a class="claim-ref g-{esc(c["grade"])}" href="evidence.html#{esc(k)}" '
                f'title="{esc(GRADE_LABEL[c["grade"]])}: {esc(c["claim"])}">{esc(k)}</a>')

    body = lab_pages.expand(body, data)
    body = re.sub(r"\{\{\s*table:\s*([a-z_]+)\s*\}\}", lambda m: render_table(m.group(1), data), body)
    body = re.sub(r"\{\{\s*lab:\s*([a-z_]+)\s*\}\}", lambda m: render_lab(m.group(1)), body)
    body = re.sub(r"\{\{\s*claim-box:\s*([A-Z0-9]+)\s*\}\}", lambda m: render_claim_box(m.group(1), data), body)
    body = re.sub(r"\{\{\s*figure:\s*([a-z0-9_]+)\s*\}\}", lambda m: render_figure(m.group(1)), body)
    body = re.sub(r"\{\{\s*counts\s*\}\}", lambda m: render_counts(data), body)
    body = re.sub(r"\[@([^\]]+)\]", cite, body)
    body = re.sub(r"\[#([A-Z0-9]+)\]", claimref, body)
    # :::kind ... ::: callouts
    def callout(m):
        kind, inner = m.group(1), m.group(2)
        titles = {"note": "Note", "gap": "Gap", "method": "How this was done",
                  "caution": "Caution", "voice": "From the founders", "key": "Key idea"}
        inner_html = MD.reset().convert(inner.strip())
        return (f'<aside class="callout c-{esc(kind)}"><p class="callout-title">'
                f'{esc(titles.get(kind, kind.title()))}</p>{inner_html}</aside>')
    body = re.sub(r"^:::([a-z]+)\n(.*?)\n:::\s*$", callout, body, flags=re.S | re.M)
    return body


FIGURES = {}


def render_figure(name: str) -> str:
    f = FIGURES.get(name)
    if not f:
        return f'<p class="build-error">No figure named <code>{esc(name)}</code>.</p>'
    return (f'<figure class="gen-figure" id="fig-{esc(name)}">'
            f'<img src="assets/img/{esc(name)}.svg" alt="{esc(f["alt"])}" loading="lazy">'
            f'<figcaption><strong>{esc(f["title"])}</strong> {md_inline(f["caption"])}</figcaption></figure>')


MD = markdown.Markdown(extensions=["tables", "footnotes", "attr_list", "def_list", "md_in_html",
                                   "sane_lists", "smarty",
                                   TocExtension(permalink=False, toc_depth="2-3")],
                       extension_configs={"smarty": {"smart_dashes": True, "smart_quotes": True}})


# --------------------------------------------------------------------------- templates
def nav_html(pages, current, groups) -> str:
    out = []
    for gname, slugs in groups:
        items = []
        for s in slugs:
            p = pages.get(s)
            if not p:
                continue
            cls = ' class="here"' if s == current else ""
            num = f'<span class="n">{p["meta"]["number"]}</span>' if p["meta"].get("number") else ""
            items.append(f'<li{cls}><a href="{s}.html">{num}<span class="t">{esc(p["meta"]["title"])}</span></a></li>')
        if items:
            out.append(f'<li class="nav-group"><p class="nav-group-title">{esc(gname)}</p><ul>{"".join(items)}</ul></li>')
    return f'<ul class="nav-list">{"".join(out)}</ul>'


def page_html(page, pages, groups, data, prev_next) -> str:
    m = page["meta"]
    slug = page["slug"]
    prev, nxt = prev_next
    pager = []
    if prev:
        pager.append(f'<a class="pager prev" href="{prev}.html"><span>Previous</span>{esc(pages[prev]["meta"]["title"])}</a>')
    if nxt:
        pager.append(f'<a class="pager next" href="{nxt}.html"><span>Next</span>{esc(pages[nxt]["meta"]["title"])}</a>')
    toc = page.get("toc", "")
    toc_block = f'<nav class="page-toc" aria-label="On this page"><p>On this page</p>{toc}</nav>' if toc and m.get("toc", True) else ""
    kicker = f'<p class="kicker">{esc(m["kicker"])}</p>' if m.get("kicker") else ""
    number = f'<p class="chapter-number">{esc(m["number"])}</p>' if m.get("number") else ""
    summary = f'<div class="lede">{MD.reset().convert(m["summary"])}</div>' if m.get("summary") else ""
    claims_used = sorted(set(page.get("claims", [])))
    cl = ""
    if claims_used:
        idx = index_by_id(data.get("claims", {}))
        lis = "".join(f'<li><a href="evidence.html#{c}"><span class="badge g-{idx[c]["grade"]}">{GRADE_LABEL[idx[c]["grade"]]}</span> {esc(idx[c]["claim"])}</a></li>'
                      for c in claims_used if c in idx)
        cl = f'<section class="chapter-claims"><h2>What this chapter rests on</h2><ol>{lis}</ol></section>'
    layout = m.get("layout", "")
    head = (f'<header class="chapter-head">{number}{kicker}<h1>{esc(m["title"])}</h1>{summary}</header>'
            if layout != "home" else "")
    if layout in ("home", "wide"):
        cl = ""
    return TEMPLATE.format(
        lang="en", head=head, article_class=f"chapter {layout}".strip(), title=esc(m["title"]), site_title=esc(SITE["title"]),
        subtitle=esc(SITE["subtitle"]), domain=esc(SITE["domain"]),
        description=esc(m.get("summary", SITE["subtitle"]))[:300],
        nav=nav_html(pages, slug, groups), kicker=kicker, number=number,
        heading=esc(m["title"]), summary=summary, toc=toc_block, body=page["html"],
        claims=cl, pager="".join(pager), built=dt.date.today().isoformat(),
        body_class=f'page-{slug} kind-{m.get("kind", "page")} layout-{m.get("layout", "default")}',
    )


TEMPLATE = """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · {site_title}</title>
<meta name="description" content="{description}">
<link rel="stylesheet" href="assets/css/book.css">
<link rel="stylesheet" href="assets/vendor/katex/katex.min.css">
<link rel="icon" href="assets/img/favicon.svg">
</head>
<body class="{body_class}">
<a class="skip" href="#main">Skip to content</a>
<header class="topbar">
  <button class="nav-toggle" aria-expanded="false" aria-controls="sidenav" aria-label="Open navigation">
    <span></span><span></span><span></span>
  </button>
  <a class="brand" href="index.html"><strong>{site_title} Lab</strong><span>research.university · {domain}</span></a>
  <div class="topbar-right">
    <a class="topbar-link" href="research.html">Research</a>
    <a class="topbar-link" href="book.html">Textbook</a>
    <a class="topbar-link" href="lab.html">Virtual lab</a>
    <a class="topbar-link" href="evidence.html">Evidence</a>
    <a class="topbar-link" href="atlas.html">Atlas</a>
    <a class="topbar-link" href="researchers.html">For researchers</a>
    <a class="topbar-link cta" href="support.html">Support the lab</a>
    <button class="theme-toggle" aria-label="Switch colour scheme" title="Switch colour scheme"></button>
  </div>
</header>
<div class="shell">
<nav class="sidenav" id="sidenav" aria-label="Contents">{nav}</nav>
<main id="main">
<article class="{article_class}">
{head}
{toc}
{body}
{claims}
</article>
<nav class="pager-wrap" aria-label="Chapter navigation">{pager}</nav>
<footer class="page-foot">
  <p>{site_title} Lab · research.university · an AI-enabled research laboratory and living textbook. Built {built}.</p>
  <p class="muted">Founded by Dr. Freedom Cheteni and Waqas &ldquo;Qas&rdquo; Nasir. <a href="methods.html">How this lab works</a> · <a href="verification.html">Verification log</a> · <a href="support.html">Support the lab</a></p>
  <p class="muted">Figures, tables and simulations are generated from the repository's data files.
  Every number traces to a source or is labelled an assumption.</p>
</footer>
</main>
</div>
<script defer src="assets/vendor/katex/katex.min.js"></script>
<script defer src="assets/vendor/katex/contrib/auto-render.min.js"></script>
<script defer src="assets/js/math.js"></script>
<script src="assets/js/lab/models.js"></script>
<script src="assets/js/lab/plot.js"></script>
<script src="assets/js/book.js"></script>
<script src="assets/js/lab/widgets.js"></script>
<script src="assets/js/atlas.js"></script>
</body>
</html>
"""


# --------------------------------------------------------------------------- bibliography
def build_bibliography(data: dict) -> str:
    items = sorted(data.get("literature", {}).get("items", []),
                   key=lambda x: (x.get("year") or 0, x.get("short", "")))
    out = []
    for it in items:
        link = (f' <a href="{esc(it["link"])}" rel="noopener">link</a>' if it.get("link") else "")
        ch = f' <span class="muted">Ch. {esc(it["chapters"])}</span>' if it.get("chapters") else ""
        note = f'<p class="bib-note">{md_inline(it["note"])}</p>' if it.get("note") else ""
        out.append(
            f'<li id="{esc(it["id"])}" class="bib-item"><p class="bib-head">'
            f'<span class="bib-id">{esc(it["id"])}</span> <strong>{esc(it["short"])}</strong> '
            f'&ldquo;{md_inline(it["title"])}&rdquo; <em>{md_inline(it.get("venue",""))}</em>.'
            f'{link}{ch} <span class="badge v-{esc((it.get("verified") or "unknown").split()[0].lower())}">'
            f'{esc(it.get("verified",""))}</span></p>'
            f'<p class="bib-finding">{md_inline(it.get("finding",""))}</p>{note}</li>')
    return f'<ol class="bib-list">{"".join(out)}</ol>'


def build_bibtex(data: dict) -> str:
    lines = ["% Frozen Alive corpus — exported from data/literature.json",
             f"% {len(data.get('literature', {}).get('items', []))} entries. Verify before submission.", ""]
    for it in data.get("literature", {}).get("items", []):
        key = it["id"]
        doi = ""
        if it.get("link", "").startswith("https://doi.org/"):
            doi = it["link"].replace("https://doi.org/", "")
        lines += [f"@article{{{key},",
                  f"  title = {{{it['title']}}},",
                  f"  note = {{{it['short']}; status: {it.get('verified','')}}},",
                  f"  journal = {{{it.get('venue','')}}},"]
        if it.get("year"):
            lines.append(f"  year = {{{it['year']}}},")
        if doi:
            lines.append(f"  doi = {{{doi}}},")
        elif it.get("link"):
            lines.append(f"  url = {{{it['link']}}},")
        lines += ["}", ""]
    return "\n".join(lines)


# --------------------------------------------------------------------------- figures
def build_figures():
    """Generate SVG figures from the data and the models."""
    import figures
    global FIGURES
    FIGURES = figures.build(os.path.join(OUT, "assets", "img"))
    return FIGURES


# --------------------------------------------------------------------------- researcher exports
def export_for_researchers(data: dict) -> None:
    """CSV for every table, the JSON schemas, and a machine-readable index of both."""
    import csv
    csv_dir = os.path.join(OUT, "data", "csv")
    os.makedirs(csv_dir, exist_ok=True)
    for name, doc in data.items():
        if not isinstance(doc, dict) or not isinstance(doc.get("items"), list) or not doc["items"]:
            continue
        rows = doc["items"]
        if not all(isinstance(r, dict) for r in rows):
            continue
        cols = []
        for r in rows:
            for k in r:
                if k not in cols:
                    cols.append(k)
        with open(os.path.join(csv_dir, f"{name}.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(cols)
            for r in rows:
                w.writerow([("; ".join(map(str, v)) if isinstance(v, list) else
                             json.dumps(v, ensure_ascii=False) if isinstance(v, dict) else v)
                            if (v := r.get(k)) is not None else "" for k in cols])
    sch = os.path.join(ROOT, "schemas")
    if os.path.isdir(sch):
        shutil.copytree(sch, os.path.join(OUT, "schemas"), dirs_exist_ok=True)
        idx = json.load(open(os.path.join(sch, "index.json"), encoding="utf-8"))
        api = {"name": "Frozen Alive Lab open data", "version": "v1",
               "built": dt.datetime.now(dt.timezone.utc).isoformat(),
               "licence": "Data and text CC BY 4.0; code MIT. Cite via CITATION.cff.",
               "repository": SITE["repo"], "datasets": idx["datasets"],
               "graph": "data/graph.json", "bibtex": "corpus.bib", "search": "search-index.json",
               "server": "Run server/app.py for REST access to the models, the research engine and a database proxy (/docs)."}
        os.makedirs(os.path.join(OUT, "api", "v1"), exist_ok=True)
        with open(os.path.join(OUT, "api", "v1", "index.json"), "w", encoding="utf-8") as f:
            json.dump(api, f, ensure_ascii=False, indent=1)


# --------------------------------------------------------------------------- main build
GROUPS = [
    ("The lab", ["index", "research", "people", "researchers", "support", "atlas", "methods", "verification"]),
    ("Instruments", ["lab", "claude-science", "citizen-science"]),
    ("The textbook", ["book", "how-to-read", "founding-story"]),
    ("I. The animal", ["ch01-subarctic", "ch02-ice", "ch03-autumn"]),
    ("II. The chemistry", ["ch04-glucose", "ch05-urea", "ch06-anaerobic", "ch07-genes"]),
    ("III. Organ by organ", ["ch08-organs", "ch09-thaw", "ch10-relatives"]),
    ("IV. Translation", ["ch11-operating-room", "ch12-pharmacology", "ch13-space"]),
    ("V. The laboratory", ["ch14-virtual-lab", "ch15-programme", "ch16-field"]),
    ("Reference", ["evidence", "corpus", "bibliography", "glossary", "updates", "colophon"]),
]

# The printed textbook: the book's own pages, in reading order, without the lab's web pages.
BOOK_PAGES = ["book", "how-to-read", "founding-story",
              "ch01-subarctic", "ch02-ice", "ch03-autumn", "ch04-glucose", "ch05-urea", "ch06-anaerobic",
              "ch07-genes", "ch08-organs", "ch09-thaw", "ch10-relatives", "ch11-operating-room",
              "ch12-pharmacology", "ch13-space", "ch14-virtual-lab", "ch15-programme", "ch16-field",
              "evidence", "corpus", "lab", "claude-science", "citizen-science", "verification",
              "bibliography", "glossary", "updates", "colophon"]


def collect_pages():
    pages = {}
    for sub in ("lab", "front", "chapters", "back"):
        d = os.path.join(CONTENT, sub)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.endswith(".md"):
                continue
            with open(os.path.join(d, fn), encoding="utf-8") as f:
                meta, body = parse_front_matter(f.read())
            slug = meta.get("slug") or fn[:-3]
            pages[slug] = {"slug": slug, "meta": meta, "raw": body, "kind": sub}
    return pages


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    data = load_data()
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    # static assets
    for sub in ("css", "js", "vendor", "fonts", "img"):
        s = os.path.join(SRC, "assets", sub)
        if os.path.isdir(s):
            shutil.copytree(s, os.path.join(OUT, "assets", sub))
    os.makedirs(os.path.join(OUT, "assets", "img"), exist_ok=True)
    shutil.copytree(DATA, os.path.join(OUT, "data"))

    figs = build_figures()
    if not args.quiet:
        print(f"figures: {len(figs)}")

    pages = collect_pages()
    # generated page bodies
    if "bibliography" in pages:
        pages["bibliography"]["raw"] += "\n\n" + build_bibliography(data)
    if "updates" in pages:
        log_dir = os.path.join(CONTENT, "updates")
        entries = sorted((f for f in os.listdir(log_dir) if f.endswith(".md")), reverse=True) \
            if os.path.isdir(log_dir) else []
        if entries:
            body = "\n\n".join(open(os.path.join(log_dir, f), encoding="utf-8").read().strip()
                                for f in entries[:60])
            pages["updates"]["raw"] += "\n\n" + body
        else:
            pages["updates"]["raw"] += "\n\nNo sweeps recorded yet.\n"

    data["_page_titles"] = {s: p["meta"].get("title", s) for s, p in pages.items()}
    order = [s for _, slugs in GROUPS for s in slugs if s in pages]
    missing = [s for s in pages if s not in order]
    if missing:
        order += sorted(missing)

    for slug in order:
        p = pages[slug]
        body = preprocess(p["raw"], data, p)
        MD.reset()
        p["html"] = MD.convert(body)
        p["toc"] = getattr(MD, "toc", "")

    for i, slug in enumerate(order):
        prev = order[i - 1] if i > 0 else None
        nxt = order[i + 1] if i + 1 < len(order) else None
        out = page_html(pages[slug], pages, GROUPS, data, (prev, nxt))
        with open(os.path.join(OUT, f"{slug}.html"), "w", encoding="utf-8") as f:
            f.write(out)

    with open(os.path.join(OUT, "data", "graph.json"), "w", encoding="utf-8") as f:
        json.dump(lab_pages.build_graph(data, {s: p["meta"] for s, p in pages.items()}), f, ensure_ascii=False)

    export_for_researchers(data)

    with open(os.path.join(OUT, "corpus.bib"), "w", encoding="utf-8") as f:
        f.write(build_bibtex(data))

    # search index
    idx = []
    for slug in order:
        p = pages[slug]
        text = re.sub(r"<[^>]+>", " ", p["html"])
        text = html.unescape(re.sub(r"\s+", " ", text))
        idx.append({"slug": slug, "title": p["meta"].get("title", slug),
                    "number": p["meta"].get("number", ""), "text": text[:12000]})
    with open(os.path.join(OUT, "search-index.json"), "w", encoding="utf-8") as f:
        json.dump(idx, f, ensure_ascii=False)

    with open(os.path.join(OUT, "build-info.json"), "w", encoding="utf-8") as f:
        json.dump({"built": dt.datetime.now(dt.timezone.utc).isoformat(), "pages": order,
                   "book_pages": [s for s in BOOK_PAGES if s in pages],
                   "counts": {k: len(v.get("items", [])) for k, v in data.items() if isinstance(v, dict)}}, f, indent=1)
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    with open(os.path.join(OUT, "CNAME"), "w") as f:
        f.write(SITE["domain"] + "\n")
    with open(os.path.join(OUT, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: https://{SITE['domain']}/sitemap.xml\n")
    today = dt.date.today().isoformat()
    urls = "".join(f"<url><loc>https://{SITE['domain']}/{s}.html</loc><lastmod>{today}</lastmod></url>" for s in order)
    with open(os.path.join(OUT, "sitemap.xml"), "w") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')

    if not args.quiet:
        print(f"pages: {len(order)} -> {OUT}")
        errs = 0
        for slug in order:
            n = pages[slug]["html"].count("build-error")
            if n:
                print(f"  !! {slug}: {n} build errors")
                errs += n
        print("build errors:", errs)

    if args.pdf:
        subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "build_pdf.py")], check=True)


if __name__ == "__main__":
    main()
