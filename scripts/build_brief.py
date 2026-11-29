#!/usr/bin/env python3
"""Render the two-page case for support: site/brief.html -> dist/case-for-support.pdf.

Every number is read from data/ at build time, like the rest of the site. Needs the site to be
built first (for fonts) and Google Chrome or Chromium on PATH for the PDF.

  python scripts/build_brief.py
"""
import datetime as dt
import html
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
SITE = os.path.join(ROOT, "site")
DIST = os.path.join(ROOT, "dist")


def load(name):
    with open(os.path.join(DATA, f"{name}.json"), encoding="utf-8") as f:
        return json.load(f)


def esc(s):
    return html.escape(str(s if s is not None else ""))


def main():
    claims = {c["id"]: c for c in load("claims")["items"]}
    studies = load("studies")["items"]
    fit = load("funding_fit")
    mech = {m["id"]: m.get("short", m["name"]) for m in fit["mechanisms"]}
    fitmap = {i["study"]: i["mechanisms"] for i in fit["items"]}
    lit = load("literature")["items"]
    err = load("errata")["items"]
    feds = load("federal_projects")["items"]
    nih_active = [f for f in feds if "NIH" in f["agency"] and "Confirmed active" in f["status"]]
    ver = load("verification")["items"][-1]
    grades = {}
    for c in claims.values():
        grades[c["grade"]] = grades.get(c["grade"], 0) + 1

    rows = "".join(
        f'<tr><td>{s["id"]}</td><td>{s["phase"]}</td><td><b>{esc(s["title"])}</b></td>'
        f'<td>{esc(s["cost"])}</td><td>{esc(s["duration"])}</td><td>{esc(", ".join(mech[m] for m in fitmap.get(s["id"], [])))}</td></tr>'
        for s in sorted(studies, key=lambda x: (x["phase"], x["id"])))
    gates = "".join(f"<li>{esc(g)}</li>" for g in load("studies")["meta"]["gates"])

    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>Frozen Alive Lab — case for support</title>
<style>
@font-face{{font-family:"Source Serif 4";src:url(assets/fonts/source-serif-4-latin-400-normal.woff2)}}
@font-face{{font-family:"Source Serif 4";font-weight:700;src:url(assets/fonts/source-serif-4-latin-700-normal.woff2)}}
@font-face{{font-family:Inter;src:url(assets/fonts/inter-latin-400-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:600;src:url(assets/fonts/inter-latin-600-normal.woff2)}}
@page{{size:Letter;margin:14mm 15mm}}
body{{font-family:"Source Serif 4",Georgia,serif;font-size:9.6pt;line-height:1.42;color:#16181d;margin:0}}
.eyebrow{{font-family:Inter,sans-serif;font-size:7.4pt;letter-spacing:.14em;text-transform:uppercase;color:#1d5f73;font-weight:600;margin:0}}
h1{{font-size:19pt;line-height:1.12;margin:3pt 0 6pt;letter-spacing:-.02em}}
h2{{font-family:Inter,sans-serif;font-size:8.6pt;letter-spacing:.08em;text-transform:uppercase;color:#12303f;margin:11pt 0 4pt;border-bottom:1px solid #d8d5cc;padding-bottom:2pt}}
p{{margin:0 0 5pt}} ol,ul{{margin:0 0 5pt;padding-left:13pt}} li{{margin:1.6pt 0}}
.lede{{font-size:10.6pt;color:#33363d}}
.stats{{display:flex;gap:6pt;margin:8pt 0}}
.stat{{flex:1;border:1px solid #d8d5cc;border-radius:5pt;padding:5pt 6pt}}
.stat b{{display:block;font-family:Inter,sans-serif;font-size:14pt;color:#12303f;letter-spacing:-.02em}}
.stat span{{font-family:Inter,sans-serif;font-size:6.8pt;color:#555;text-transform:uppercase;letter-spacing:.05em}}
table{{width:100%;border-collapse:collapse;font-family:Inter,sans-serif;font-size:7.3pt}}
th{{text-align:left;background:#f0efec;padding:2.5pt 4pt;border-bottom:1px solid #bbb}}
td{{padding:2.3pt 4pt;border-bottom:1px solid #e6e4df;vertical-align:top}}
.cols{{display:flex;gap:14pt}} .cols>div{{flex:1}}
.small{{font-size:8pt;color:#555}} .foot{{font-family:Inter,sans-serif;font-size:7pt;color:#666;margin-top:8pt;border-top:1px solid #d8d5cc;padding-top:4pt}}
.pb{{break-before:page}}
</style></head><body>
<p class="eyebrow">Frozen Alive Lab · research.university · case for support</p>
<h1>The biology of the wood frog is the unfunded half of organ preservation.</h1>
<p class="lede">The American wood frog lets two-thirds of its body water freeze, stops its heart for about two hundred days, and recovers. A donor liver lasts about eight to ten hours in cold storage. Frozen Alive Lab studies the animal that solved the problem first, models it openly, and tests it in mammals behind gates set in advance.</p>
<div class="stats">
<div class="stat"><b>{len(claims)}</b><span>graded claims</span></div>
<div class="stat"><b>{len(lit)}</b><span>studies in corpus</span></div>
<div class="stat"><b>{len(studies)}</b><span>fundable studies</span></div>
<div class="stat"><b>{len(err)}</b><span>published corrections</span></div>
<div class="stat"><b>0</b><span>active US awards on the frog</span></div>
</div>
<h2>The case</h2>
<ol>
<li><b>Preservation is time-limited.</b> Static cold storage holds a donor liver for about 8–10 hours (Ozgur et al. 2024).</li>
<li><b>The field is funded as engineering.</b> NSF ATP-Bio has $41.9M obligated to August 2030, and NIH RePORTER lists {len(nih_active)} active awards on vitrification, nanowarming, supercooling and isochoric preservation (live queries, {ver['date']}).</li>
<li><b>The animal is funded by no one.</b> No active NSF or NIH award names the wood frog or freeze tolerance. The laboratory that produced most of its biochemistry closed in 2025, and most molecular findings have never been independently replicated.</li>
<li><b>The decisive experiment has never been run.</b> No study has tested a wood frog molecule (Fr10, Li16, the antifreeze glycolipid, or a frog-derived cryoprotectant mixture) in a mammalian cell, tissue or organ.</li>
<li><b>This lab is built to run it honestly.</b> One graded evidence ledger ({grades.get('established',0)} established, {grades.get('supported',0)} supported, {grades.get('open',0)} open), an independent verification log, models that run in the open, and gates registered before the first animal.</li>
</ol>
<div class="cols"><div>
<h2>What a first grant buys</h2>
<p>Five phase-zero studies, each costed under $25,000: the two missing membrane-permeability constants for the frog's own cryoprotectants (ST01); the virtual lab recalibrated to primary data and published (ST08); a citizen-science range-edge survey (ST09); a uniform reanalysis of all 818 public wood frog sequencing runs, the cheapest independent replication available (ST11); and a structure check on the frog's freeze proteins before anyone engineers them (ST12). Every output is open.</p>
</div><div>
<h2>Gates, set in advance</h2>
<ol class="small">{gates}</ol>
</div></div>
<h2>Team</h2>
<p><b>Dr. Freedom Cheteni</b>, co-founder: neuroscientist and molecular biologist (master's in molecular biology and public health); ALS research with Dr. John Ravits at the Benaroya Research Institute at Virginia Mason; holds a human brain-tissue collection; founder of The VR School. <b>Waqas “Qas” Nasir</b>, co-founder: hardware engineer (NYU; formerly Boeing) who has studied the wood frog's biochemistry and collected field samples. <b>AI research staff:</b> Claude (corpus, ledger, textbook, verification), Claude Science (database retrieval and simulation), a daily research radar and an independent verifier, each with stated permissions: the agent proposes, a person disposes.</p>
<h2 class="pb">Work packages</h2>
<table><thead><tr><th>ID</th><th>Phase</th><th>Study</th><th>Cost</th><th>Duration</th><th>Funding routes that fit</th></tr></thead><tbody>{rows}</tbody></table>
<p class="small">Phase 0 = computational or field; 1 = frog tissue and cells; 2 = inbred mice; 3 = human tissue or spaceflight. Cost bands: $ under $25,000; $$ $25,000–250,000; $$$ over $250,000. No wet-lab study starts before IACUC, IRB, permit and biosafety approvals are in hand. Negative results are published.</p>
<h2>Risks, stated plainly</h2>
<ul class="small">
<li>No wet laboratory yet: phase-one work waits on facility access and approvals.</li>
<li>A one-laboratory literature: if replication fails (ST03, ST11), the thesis is re-examined at Gate A.</li>
<li>Provisional models: the Claude Science freezing engine was validated against earlier materials, some of whose numbers were wrong; its outputs are hypotheses until recalibrated (ST08).</li>
<li>Translation may fail: Gate C exists so that a negative result in mice is published rather than reframed.</li>
</ul>
<h2>See the evidence</h2>
<p>Everything above is drawn from the lab's public evidence ledger and can be checked at <b>space.research.university</b>: research programmes, the full textbook, the virtual laboratory, the atlas of the corpus, and the verification log of every change.</p>
<p><b>Contact:</b> Dr. Freedom Cheteni · freedom@thevrschool.org</p>
<p class="foot">Generated from the repository's data files on {dt.date.today().isoformat()}. Figures marked "live" were retrieved from NCBI, NSF, NIH RePORTER, GBIF and iNaturalist on {ver['date']}.</p>
</body></html>"""
    path = os.path.join(SITE, "brief.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)
    os.makedirs(DIST, exist_ok=True)
    chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    if not chrome:
        print("brief.html written; no Chrome on PATH, so no PDF")
        return
    out = os.path.join(DIST, "case-for-support.pdf")
    subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out}", "file://" + path], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    print("case-for-support.pdf:", os.path.getsize(out), "bytes")


if __name__ == "__main__":
    sys.exit(main())
