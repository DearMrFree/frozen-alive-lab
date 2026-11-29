"""Renderers for the lab-level pages: home, research programmes, people, support, atlas,
verification and the Claude Science workbench.

Every number shown is computed from data/ at build time. Nothing here is typed by hand.
build.py sets H to itself so these functions can use its helpers (esc, md_inline, ...).
"""
from __future__ import annotations

import json
import os
import re

H = None  # the build module, injected by build.py


def _idx(data, name):
    return {it["id"]: it for it in data.get(name, {}).get("items", []) if "id" in it}


def _grade_counts(claims):
    out = {}
    for c in claims:
        out[c["grade"]] = out.get(c["grade"], 0) + 1
    return out


GRADE_ORDER = ["established", "supported", "contested", "unverified", "open"]


def grade_bar(claims) -> str:
    n = len(claims) or 1
    gc = _grade_counts(claims)
    segs = "".join(
        f'<span class="gb g-{g}" style="flex:{gc[g]}" title="{gc[g]} {H.GRADE_LABEL[g].lower()}"></span>'
        for g in GRADE_ORDER if gc.get(g))
    legend = " · ".join(f'<span class="g-{g}">{gc[g]} {H.GRADE_LABEL[g].lower()}</span>'
                        for g in GRADE_ORDER if gc.get(g))
    return f'<div class="grade-bar" aria-hidden="true">{segs}</div><p class="grade-legend">{legend}</p>'


def claim_link(cid, data) -> str:
    c = _idx(data, "claims").get(cid)
    if not c:
        return H.esc(cid)
    return (f'<a class="claim-ref g-{c["grade"]}" href="evidence.html#{cid}" '
            f'title="{H.esc(H.GRADE_LABEL[c["grade"]])}: {H.esc(c["claim"])}">{cid}</a>')


def gap_line(gid, data) -> str:
    """A gap can be an open claim (C..) or a missing parameter (V..)."""
    if gid.startswith("C"):
        c = _idx(data, "claims").get(gid)
        if c:
            return f'{claim_link(gid, data)} {H.md_inline(c["claim"])}'
    if gid.startswith("V"):
        v = _idx(data, "vl_inputs").get(gid)
        if v:
            return (f'<a class="claim-ref g-open" href="corpus.html#vl">{gid}</a> '
                    f'{H.md_inline(v.get("parameter", ""))}')
    return H.esc(gid)


# ------------------------------------------------------------------ home
def hero_stats(data) -> str:
    claims = data["claims"]["items"]
    ds = _idx(data, "datasets")
    inat = re.search(r"([\d,]+) observations by ([\d,]+) observers", ds.get("D11", {}).get("identifier", ""))
    studies = data["studies"]["items"]
    nih_active = sum(1 for f in data["federal_projects"]["items"] if "NIH" in f.get("agency", "")
                     and "Confirmed active" in f.get("status", ""))
    tiles = [
        (len(claims), "graded claims", "evidence.html", "Every assertion marked established, supported, contested, unverified or open"),
        (len(data["literature"]["items"]), "studies in the corpus", "bibliography.html", "Each with what was actually checked"),
        (len(studies), "fundable studies", "support.html#work", "Each closing a named gap, behind gates set in advance"),
        (len(data["errata"]["items"]), "published corrections", "corpus.html#errata", "Most against our own earlier materials"),
    ]
    if inat:
        tiles.append((inat.group(1), "citizen observations", "citizen-science.html",
                      f"iNaturalist, by {inat.group(2)} people (live count, {data['verification']['items'][-1]['date']})"))
    tiles.append(("5.15 Gb", "genome, unannotated", "corpus.html#datasets", "GCA_028564925.1 — an open infrastructure gap"))
    out = "".join(f'<a class="stat" href="{h}"><span class="stat-n">{n}</span>'
                  f'<span class="stat-l">{H.esc(l)}</span><span class="stat-d">{H.esc(d)}</span></a>'
                  for n, l, h, d in tiles)
    return f'<div class="stat-grid">{out}</div>'


def programme_cards(data) -> str:
    claims = _idx(data, "claims")
    cards = []
    for p in data["programmes"]["items"]:
        cl = [claims[c] for c in p["claims"] if c in claims]
        n_open = len(p["open"])
        cards.append(
            f'<a class="prog-card" href="research.html#{p["id"]}">'
            f'<span class="prog-id">{p["id"]}</span><h3>{H.esc(p["title"])}</h3>'
            f'<p class="prog-short">{H.esc(p["short"])}</p>'
            f'<p class="prog-q">{H.esc(p["question"])}</p>'
            f'{grade_bar(cl)}'
            f'<p class="prog-meta">{len(p["studies"])} studies · {n_open} open questions</p></a>')
    return f'<div class="prog-grid">{"".join(cards)}</div>'


KNOWN = ["C06", "C12", "C15", "C17", "C01", "C35"]
UNKNOWN = ["C23", "C43", "C47", "C60", "V29", "V30"]


def known_unknown(data) -> str:
    claims = _idx(data, "claims")
    k = "".join(f'<li>{claim_link(c, data)} {H.md_inline(claims[c]["claim"])}</li>' for c in KNOWN if c in claims)
    u = "".join(f"<li>{gap_line(g, data)}</li>" for g in UNKNOWN)
    return (f'<div class="ku"><div class="ku-col ku-known"><h3>What is settled</h3><ul>{k}</ul>'
            f'<p><a href="evidence.html">All {len(claims)} claims &rarr;</a></p></div>'
            f'<div class="ku-col ku-unknown"><h3>What nobody knows yet</h3><ul>{u}</ul>'
            f'<p><a href="research.html">The research programme &rarr;</a></p></div></div>')


def latest_verification(data) -> str:
    a = data["verification"]["items"][-1]
    checks = "".join(f'<li><strong>{H.esc(c["resource"])}</strong> — {H.md_inline(c["result"])}</li>'
                     for c in a["checks"][:4])
    return (f'<div class="verify-panel"><p class="vp-date">Last verified <time>{a["date"]}</time></p>'
            f'<p>{H.md_inline(a["outcome"])}</p><ul>{checks}</ul>'
            f'<p><a href="verification.html">The verification log &rarr;</a></p></div>')


# ------------------------------------------------------------------ research
def programmes(data) -> str:
    claims = _idx(data, "claims")
    studies = _idx(data, "studies")
    funding = _idx(data, "funding_programs")
    dsets = _idx(data, "datasets")
    titles = data.get("_page_titles", {})
    out = []
    for p in data["programmes"]["items"]:
        cl = [claims[c] for c in p["claims"] if c in claims]
        settled = [c for c in cl if c["grade"] in ("established", "supported")][:6]
        settled_li = "".join(f'<li>{claim_link(c["id"], data)} {H.md_inline(c["claim"])}</li>' for c in settled)
        open_li = "".join(f"<li>{gap_line(g, data)}</li>" for g in p["open"])
        st_li = "".join(
            f'<li><a href="support.html#{s}"><strong>{s}</strong></a> {H.esc(studies[s]["title"])} '
            f'<span class="muted">· phase {studies[s]["phase"]} · {H.esc(studies[s]["cost"])} · {H.esc(studies[s]["duration"])}</span></li>'
            for s in p["studies"] if s in studies)
        ch = " · ".join(f'<a href="{c}.html">{H.esc(titles.get(c, c))}</a>' for c in p["chapters"])
        inst = " · ".join(f'<a href="lab.html#lab-{i}">{H.esc(H.LAB_SPECS[i]["title"])}</a>'
                          for i in p["instruments"] if i in H.LAB_SPECS) or '<span class="muted">—</span>'
        fu = " · ".join(f'<a href="{H.esc(funding[f].get("url", "support.html"))}" rel="noopener">{H.esc(funding[f]["program"])}</a>'
                        for f in p["funding"] if f in funding) or '<span class="muted">—</span>'
        dd = " · ".join(H.esc(dsets[d]["resource"]) for d in p["datasets"] if d in dsets) or '<span class="muted">—</span>'
        out.append(
            f'<section class="programme" id="{p["id"]}"><header><span class="prog-id">{p["id"]}</span>'
            f'<h2>{H.esc(p["title"])}</h2><p class="prog-q">{H.esc(p["question"])}</p></header>'
            f'<p>{H.md_inline(p["why"])}</p>{grade_bar(cl)}'
            f'<div class="prog-cols"><div><h4>What the programme can state</h4><ul class="claim-list">{settled_li}</ul></div>'
            f'<div><h4>What it is trying to find out</h4><ul class="claim-list">{open_li}</ul></div></div>'
            f'<h4>Studies</h4><ul class="study-list">{st_li}</ul>'
            f'<dl class="prog-dl"><dt>Textbook</dt><dd>{ch}</dd><dt>Instruments</dt><dd>{inst}</dd>'
            f'<dt>Data</dt><dd>{dd}</dd><dt>Funding routes</dt><dd>{fu}</dd></dl></section>')
    return "".join(out)


# ------------------------------------------------------------------ people
def people(data, kind) -> str:
    progs = _idx(data, "programmes")
    out = []
    for p in data["people"]["items"]:
        if p["kind"] != kind:
            continue
        links = " ".join(f'<a href="{H.esc(u)}" rel="noopener">{H.esc(l)}</a>' for l, u in p.get("links", []))
        focus = " · ".join(f'<a href="research.html#{f}">{H.esc(progs[f]["title"])}</a>' for f in p.get("focus", []) if f in progs)
        extra = ""
        if p.get("may"):
            extra = (f'<div class="perm"><p><strong>May</strong></p><ul>{"".join(f"<li>{H.esc(m)}</li>" for m in p["may"])}</ul>'
                     f'<p><strong>May not</strong></p><ul>{"".join(f"<li>{H.esc(m)}</li>" for m in p["may_not"])}</ul></div>')
        out.append(f'<article class="person {kind}" id="{p["id"]}"><h3>{H.esc(p["name"])}</h3>'
                   f'<p class="person-role">{H.esc(p["role"])}</p><p>{H.md_inline(p["bio"])}</p>'
                   f'{f"<p class=person-focus>Programmes: {focus}</p>" if focus else ""}'
                   f'{f"<p class=person-links>{links}</p>" if links else ""}{extra}</article>')
    return f'<div class="people-grid">{"".join(out)}</div>'


# ------------------------------------------------------------------ support
def work_packages(data) -> str:
    studies = data["studies"]["items"]
    fit = {it["study"]: it["mechanisms"] for it in data["funding_fit"]["items"]}
    mech = {m["id"]: m.get("short", m["name"]) for m in data["funding_fit"]["mechanisms"]}
    progs = {s: p["id"] for p in data["programmes"]["items"] for s in p["studies"]}
    rows = []
    for s in sorted(studies, key=lambda x: (x["phase"], x["id"])):
        gaps = ", ".join(gap_line(g, data) if re.fullmatch(r"[CV]\d+", g) else H.esc(g) for g in s["gap"])
        m = " ".join(f'<span class="pill">{H.esc(mech[x])}</span>' for x in fit.get(s["id"], []))
        rows.append(f'<tr id="{s["id"]}"><td><strong>{s["id"]}</strong></td><td>{s["phase"]}</td>'
                    f'<td><strong>{H.esc(s["title"])}</strong><br><span class="muted">{H.md_inline(s["question"])}</span></td>'
                    f'<td>{gaps}</td><td>{H.esc(s["cost"])}</td><td>{H.esc(s["duration"])}</td>'
                    f'<td><a href="research.html#{progs.get(s["id"], "")}">{progs.get(s["id"], "")}</a></td><td>{m}</td></tr>')
    note = H.md_inline(data["studies"]["meta"]["note"])
    return (f'<figure class="data-table"><figcaption><strong>Work packages</strong> '
            f'<span class="muted">{len(studies)} studies</span></figcaption><p class="table-note">{note}</p>'
            f'<div class="table-scroll"><table class="sortable"><thead><tr><th>ID</th><th>Phase</th><th>Study</th>'
            f'<th>Closes</th><th>Cost</th><th>Duration</th><th>Programme</th><th>Fits</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div></figure>')


def mechanisms(data) -> str:
    li = "".join(f'<li><strong>{H.esc(m["name"])}.</strong> {H.md_inline(m["note"])}</li>'
                 for m in data["funding_fit"]["mechanisms"])
    return f'<ul class="mech-list">{li}</ul><p class="muted">{H.md_inline(data["funding_fit"]["meta"]["note"])}</p>'


def gates(data) -> str:
    g = "".join(f"<li>{H.md_inline(x)}</li>" for x in data["studies"]["meta"]["gates"])
    r = "".join(f"<li>{H.md_inline(x)}</li>" for x in data["studies"]["meta"]["standing_rules"])
    return f'<ol class="gates">{g}</ol><h3>Standing rules</h3><ul>{r}</ul>'


def funding_landscape(data) -> str:
    rows = []
    for f in data["federal_projects"]["items"]:
        if "Confirmed active" not in f.get("status", "") and "Confirmed (NSF" not in f.get("status", ""):
            continue
        rows.append(f'<tr><td>{H.esc(f["agency"])}</td><td><code>{H.esc(f["award"])}</code></td>'
                    f'<td>{H.esc(f["title"])}</td><td>{H.esc(f["pis"])}</td><td>{H.esc(f["end"])}</td>'
                    f'<td>{H.esc(f["amount"])}</td></tr>')
    return (f'<figure class="data-table"><figcaption><strong>Active federal awards in subzero preservation</strong> '
            f'<span class="muted">{len(rows)} confirmed by live query</span></figcaption>'
            f'<div class="table-scroll"><table class="sortable"><thead><tr><th>Agency</th><th>Award</th><th>Title</th>'
            f'<th>PI(s)</th><th>Ends</th><th>Amount</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
            f'<p class="table-note">None of these funds the wood frog itself {claim_link("C48", data)}.</p></figure>')


# ------------------------------------------------------------------ verification
def verification_log(data) -> str:
    out = []
    for a in reversed(data["verification"]["items"]):
        checks = "".join(
            f'<tr><td>{H.esc(c["resource"])}</td><td>{H.md_inline(c["query"])}</td><td>{H.md_inline(c["result"])}'
            f'{"<br><span class=muted>" + H.md_inline(c["note"]) + "</span>" if c.get("note") else ""}</td>'
            f'<td>{", ".join(claim_link(x, data) if x.startswith("C") else H.esc(x) for x in c["bears_on"])}</td></tr>'
            for c in a["checks"])
        nd = "".join(f"<li>{H.md_inline(x)}</li>" for x in a.get("not_done", []))
        out.append(
            f'<section class="audit" id="{a["id"]}"><h2>{H.esc(a["title"])}, <time>{a["date"]}</time></h2>'
            f'<dl class="prog-dl"><dt>Who</dt><dd>{H.md_inline(a["who"])}</dd><dt>Scope</dt><dd>{H.md_inline(a["scope"])}</dd>'
            f'<dt>Method</dt><dd>{H.md_inline(a["method"])}</dd><dt>Outcome</dt><dd>{H.md_inline(a["outcome"])}</dd></dl>'
            f'<h3>Live checks</h3><div class="table-scroll"><table><thead><tr><th>Resource</th><th>Query</th>'
            f'<th>Result</th><th>Bears on</th></tr></thead><tbody>{checks}</tbody></table></div>'
            f'<h3>Not done</h3><ul>{nd}</ul></section>')
    return "".join(out)


def claim_changes(data) -> str:
    rows = []
    for c in data["claims"]["items"]:
        for h in c.get("history", []):
            before = h.get("grade_before")
            gb = (f'<span class="badge g-{before}">{H.GRADE_LABEL[before]}</span> &rarr; ' if before else "")
            what = "Added" if h.get("note") == "added" else ("Reworded" if h.get("claim_before") else ("Regraded" if before else "Detail or sources updated"))
            was = f'<br><span class="muted">Was: {H.md_inline(h["claim_before"])}</span>' if h.get("claim_before") else ""
            rows.append(f'<tr><td>{claim_link(c["id"], data)}</td><td>{h["date"]}</td><td>{what}</td>'
                        f'<td>{gb}<span class="badge g-{c["grade"]}">{H.GRADE_LABEL[c["grade"]]}</span></td>'
                        f'<td>{H.md_inline(c["claim"])}{was}</td></tr>')
    return (f'<figure class="data-table"><figcaption><strong>Every change to the ledger</strong> '
            f'<span class="muted">{len(rows)} entries, read from claims.json</span></figcaption>'
            f'<div class="table-scroll"><table class="sortable"><thead><tr><th>Claim</th><th>Date</th><th>Change</th>'
            f'<th>Grade</th><th>Claim now</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div></figure>')


# ------------------------------------------------------------------ engine
def engine_runs(data) -> str:
    e = data["engine_runs"]
    cal = e["calibration"]
    labels = {"sphere_radius_cm": ("Frog modelled as a sphere of radius", "cm"),
              "h_surface_W_m2K": ("Surface conductance (the one fitted parameter)", "W m⁻² K⁻¹"),
              "Tf0_C": ("Body-fluid freezing point, glucose and urea loaded", "°C"),
              "ice_eq_at_hold": ("Equilibrium ice at −3 °C, fraction of body water", ""),
              "halftime_h": ("Ice half-time (fitted to the compendium's 6.5 h)", "h"),
              "ice_at_24h": ("Ice at 24 h, fraction of body water (a prediction)", ""),
              "mean_rate_0_24h_pct_per_h": ("Mean ice-formation rate over 24 h", "% per h"),
              "min_cell_volume_rel": ("Minimum cell volume, V/V₀", "")}
    cal_rows = "".join(f'<tr><th scope=row>{H.esc(labels.get(k, (k, ""))[0])}</th><td>{v}</td><td>{labels.get(k, ("", ""))[1]}</td></tr>'
                       for k, v in cal.items())
    arms = "".join(
        f'<tr><td>{H.esc(a["label"])}</td><td>{H.esc(a["geometry"])}, {a["half_thickness_mm"]} mm</td><td>{a["hold_c"]}</td>'
        f'<td>{"seeded" if a["nucleation"] else "none"}</td><td>{a["ice_pct"]}</td><td>{a["osm_max"]}</td>'
        f'<td>{a["vmin"]}</td><td>{a["hours_below_threshold"]}</td><td>{a["core_lag_c"]}</td></tr>'
        for a in e["items"])
    sweep = "".join(f'<tr><td>{s["fold"]}×</td><td>{s["tf0_c"]}</td><td>{s["ice_pct"]}</td></tr>' for s in e["glucose_sweep"])
    return (f'<aside class="callout c-caution"><p class="callout-title">Status: provisional</p><p>{H.md_inline(e["meta"]["status"])}</p>'
            f'<p>{H.md_inline(e["meta"]["note"])}</p></aside>'
            f'<h3>Calibration against a 14 g frog at −3 °C</h3><table class="counts"><tbody>{cal_rows}</tbody></table>'
            f'<h3>Five protocol arms</h3><div class="table-scroll"><table class="sortable"><thead><tr><th>Arm</th><th>Geometry</th>'
            f'<th>Hold (°C)</th><th>Nucleation</th><th>Ice (% of water)</th><th>Max ext. osm (osmol/L)</th><th>Min V/V₀</th>'
            f'<th>h below assumed threshold</th><th>Max core–bath lag (°C)</th></tr></thead><tbody>{arms}</tbody></table></div>'
            f'<h3>Glucose surge against equilibrium ice</h3><table class="counts"><thead><tr><th>Surge assumed</th><th>Freezing point (°C)</th>'
            f'<th>Ice at −3 °C (% of body water)</th></tr></thead><tbody>{sweep}</tbody></table>')


# ------------------------------------------------------------------ atlas
def atlas_mount() -> str:
    types = [("programme", "Programme"), ("claim", "Claim"), ("study", "Study"), ("paper", "Paper"),
             ("lab", "Laboratory"), ("chapter", "Chapter"), ("dataset", "Dataset"), ("funding", "Funding")]
    chips = "".join(f'<label class="chip t-{t}"><input type="checkbox" data-type="{t}" checked> {l}</label>' for t, l in types)
    return (f'<div class="atlas" id="atlas"><div class="atlas-tools">{chips}'
            f'<input type="search" class="atlas-search" placeholder="Find a node…" aria-label="Find a node"></div>'
            f'<div class="atlas-body"><svg class="atlas-svg" role="img" aria-label="Knowledge graph of the corpus"></svg>'
            f'<aside class="atlas-panel" aria-live="polite"><p class="muted">Select a node to see what it connects to. '
            f'Drag to move, scroll to zoom.</p></aside></div>'
            f'<noscript><p>The atlas needs JavaScript. Its data is <a href="data/graph.json">graph.json</a>.</p></noscript></div>')


def build_graph(data, page_meta) -> dict:
    nodes, edges, seen = [], [], set()
    claims = _idx(data, "claims")
    lit = _idx(data, "literature")
    labs = _idx(data, "labs")
    studies = _idx(data, "studies")
    dsets = _idx(data, "datasets")
    funds = _idx(data, "funding_programs")
    feds = _idx(data, "federal_projects")
    ch_by_num = {m.get("number"): s for s, m in page_meta.items() if m.get("number")}

    def add(nid, typ, label, url, **kw):
        if nid in seen:
            return
        seen.add(nid)
        nodes.append(dict(id=nid, type=typ, label=label, url=url, **kw))

    def link(a, b):
        if a in seen and b in seen and a != b:
            edges.append([a, b])

    for p in data["programmes"]["items"]:
        add(p["id"], "programme", p["title"], f"research.html#{p['id']}", detail=p["question"])
    for c in claims.values():
        add(c["id"], "claim", c["claim"], f"evidence.html#{c['id']}", grade=c["grade"], detail=c.get("detail", ""))
    for s in studies.values():
        add(s["id"], "study", s["title"], f"support.html#{s['id']}", detail=s["question"])
    for pid, pp in lit.items():
        add(pid, "paper", f'{pp["short"]}: {pp["title"]}', f"bibliography.html#{pid}", detail=pp.get("finding", ""),
            status=pp.get("verified", ""))
    for lid, l in labs.items():
        add(lid, "lab", f'{l["name"]} ({l["institution"]})', "people.html#field", detail=l.get("focus", ""))
    for d in dsets.values():
        add(d["id"], "dataset", d["resource"], "corpus.html#datasets", detail=d.get("identifier", ""))
    for f in funds.values():
        add(f["id"], "funding", f["program"], "support.html#landscape", detail=f.get("focus", ""))
    for f in feds.values():
        if "active" in f.get("status", "").lower() or "Confirmed (NSF" in f.get("status", ""):
            add(f["id"], "funding", f'{f["award"]}: {f["title"]}', "support.html#landscape", detail=f.get("pis", ""))
    for s, m in page_meta.items():
        if m.get("number"):
            add(s, "chapter", f'{m["number"]}. {m["title"]}', f"{s}.html", detail=m.get("summary", ""))
    for p in data["programmes"]["items"]:
        for k in ("claims", "studies", "funding", "datasets", "chapters"):
            for x in p.get(k, []):
                link(p["id"], x)
    for c in claims.values():
        for r in c.get("refs", []):
            link(c["id"], r)
        if c.get("chapter") in ch_by_num:
            link(c["id"], ch_by_num[c["chapter"]])
    for s in studies.values():
        for g in s.get("gap", []):
            link(s["id"], g)
        for r in s.get("refs", []):
            link(s["id"], r)
        for l in s.get("partners", []):
            link(s["id"], l)
    for pid, pp in lit.items():
        for l in re.split(r"[,\s]+", pp.get("labs", "") or ""):
            link(pid, l)
    used = {a for e in edges for a in e}
    nodes = [n for n in nodes if n["id"] in used]
    return {"generated": "build", "nodes": nodes, "edges": edges}


# ------------------------------------------------------------------ raster figures
CS_FIGS = {
    "cs_protocols": ("Five protocol arms in the Claude Science engine.",
                     "(a) Seeded nucleation and the recalescence exotherm; (b) ice as a share of tissue water; "
                     "(c) relative cell volume against an assumed threshold; (d) a 10 mm organ lagging its bath. "
                     "Provisional parameters; see the status box below."),
    "cs_validation": ("Calibration against the earlier compendium's whole-frog observables.",
                      "A 14 g frog modelled as a sphere at −3 °C, with one fitted parameter (surface conductance). "
                      "Several targets are unconfirmed or wrong as worded (E46), so this shows the engine works, not that it is right."),
}


def figure_cs(name: str) -> str:
    t, c = CS_FIGS.get(name, (name, ""))
    return (f'<figure class="gen-figure raster" id="fig-{name}"><img src="assets/img/{name}.png" alt="{H.esc(t)}" loading="lazy">'
            f'<figcaption><strong>{H.esc(t)}</strong> {H.md_inline(c)}</figcaption></figure>')


# ------------------------------------------------------------------ researchers
def datasets_index(data) -> str:
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "schemas", "index.json")
    if not os.path.isfile(path):
        return '<p class="build-error">Run scripts/make_schemas.py.</p>'
    rows = "".join(
        f'<tr><td><strong>{H.esc(d["name"])}</strong></td><td>{d["records"]}</td><td>{H.md_inline(d["description"])[:220]}</td>'
        f'<td><a href="{d["json"]}">JSON</a> · <a href="{d["csv"]}">CSV</a> · <a href="{d["schema"]}">schema</a></td></tr>'
        for d in json.load(open(path, encoding="utf-8"))["datasets"])
    return (f'<figure class="data-table"><figcaption><strong>Open data</strong> '
            f'<span class="muted">every table in the corpus, three formats</span></figcaption>'
            f'<div class="table-scroll"><table class="sortable"><thead><tr><th>Dataset</th><th>Records</th>'
            f'<th>What it is</th><th>Download</th></tr></thead><tbody>{rows}</tbody></table></div>'
            f'<p class="table-note">Machine-readable index: <a href="api/v1/index.json">api/v1/index.json</a>. '
            f'Licence: data and text CC BY 4.0, code MIT.</p></figure>')


def data_dictionary(data) -> str:
    sch_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "schemas")
    out = []
    for name in ("claims", "literature", "studies", "programmes", "errata", "verification", "datasets", "federal_projects"):
        path = os.path.join(sch_dir, f"{name}.schema.json")
        if not os.path.isfile(path):
            continue
        s = json.load(open(path, encoding="utf-8"))
        item = s["properties"]["items"]["items"]
        req = set(item.get("required", []))
        rows = "".join(
            f'<tr><td><code>{H.esc(k)}</code>{" <span class=muted>required</span>" if k in req else ""}</td>'
            f'<td>{H.esc(v["type"] if isinstance(v["type"], str) else " | ".join(v["type"]))}</td>'
            f'<td>{H.md_inline(v.get("description", ""))}'
            f'{" Allowed: " + ", ".join(map(str, v["enum"])) + "." if v.get("enum") else ""}</td></tr>'
            for k, v in item["properties"].items())
        out.append(f'<h3 id="dict-{name}"><code>{name}.json</code></h3><p>{H.md_inline(s["description"])}</p>'
                   f'<div class="table-scroll"><table><thead><tr><th>Field</th><th>Type</th><th>Meaning</th></tr></thead>'
                   f'<tbody>{rows}</tbody></table></div>')
    return "".join(out)


def repo_links(data) -> str:
    r = H.SITE["repo"]
    links = [("Propose a paper", f"{r}/issues/new?template=propose-study.yml"),
             ("Report a correction", f"{r}/issues/new?template=report-correction.yml"),
             ("Challenge a claim", f"{r}/issues/new?template=challenge-claim.yml"),
             ("Report a data or model problem", f"{r}/issues/new?template=data-or-model.yml"),
             ("Browse the code", r)]
    return '<p class="home-cta">' + " ".join(f'<a class="btn" href="{H.esc(u)}" rel="noopener">{H.esc(l)}</a>' for l, u in links) + "</p>"


# ------------------------------------------------------------------ dispatcher
DIRECTIVES = {
    "hero-stats": hero_stats, "programme-cards": programme_cards, "known-unknown": known_unknown,
    "latest-verification": latest_verification, "programmes": programmes,
    "founders": lambda d: people(d, "founder"), "ai-staff": lambda d: people(d, "ai"),
    "work-packages": work_packages, "mechanisms": mechanisms, "gates": gates,
    "funding-landscape": funding_landscape, "verification-log": verification_log,
    "claim-changes": claim_changes, "engine-runs": engine_runs, "atlas": lambda d: atlas_mount(),
    "datasets-index": datasets_index, "data-dictionary": data_dictionary, "repo-links": repo_links,
}


def expand(body: str, data: dict) -> str:
    body = re.sub(r"\{\{\s*figure-cs:\s*([a-z0-9_]+)\s*\}\}", lambda m: figure_cs(m.group(1)), body)
    body = re.sub(r"\{\{\s*n:([a-z_]+)\s*\}\}",
                  lambda m: str(len(data.get(m.group(1), {}).get("items", []))), body)

    def rep(m):
        fn = DIRECTIVES.get(m.group(1))
        if not fn:
            return m.group(0)
        return fn(data)
    return re.sub(r"\{\{\s*([a-z\-]+)\s*\}\}", rep, body)
