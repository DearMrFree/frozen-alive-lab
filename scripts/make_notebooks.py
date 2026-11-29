#!/usr/bin/env python3
"""Write notebooks/*.ipynb. Execute them with:

  jupyter nbconvert --to notebook --execute --inplace notebooks/0[1-3]*.ipynb

Notebook 04 queries live databases and is left unexecuted in the repository.
"""
import os

import nbformat as nbf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "notebooks")

SETUP = """import os, sys
ROOT = os.path.abspath(os.path.join(os.getcwd(), '..')) if os.path.basename(os.getcwd()) == 'notebooks' else os.getcwd()
sys.path.insert(0, ROOT)
from labcore import corpus
import matplotlib
import matplotlib.pyplot as plt
plt.rcParams.update({'figure.dpi': 110, 'axes.spines.top': False, 'axes.spines.right': False})"""


def nb(cells):
    n = nbf.v4.new_notebook()
    n.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    n.cells = [nbf.v4.new_markdown_cell(c[3:]) if c.startswith("md:") else nbf.v4.new_code_cell(c) for c in cells]
    return n


NB1 = [
    "md:# 1. A tour of the corpus\n\nEvery number below is read from `data/`, the files that also build the website. "
    "The grades mean what the methods page says: established, supported, contested, unverified, open.",
    SETUP,
    "corpus.grade_counts()",
    "md:## Grades by domain",
    """import pandas as pd
claims = corpus.to_frame('claims')
table = pd.crosstab(claims['domain'], claims['grade'])[[g for g in ['established','supported','contested','unverified','open'] if g in claims['grade'].unique()]]
table""",
    """colors = {'established':'#1f7a5e','supported':'#1d5f73','contested':'#b0612a','unverified':'#a33a2a','open':'#6a4fb0'}
ax = table.plot(kind='barh', stacked=True, figsize=(7, 3.6), color=[colors[c] for c in table.columns], width=0.75)
ax.set_xlabel('claims'); ax.set_ylabel(''); ax.legend(frameon=False, fontsize=8, loc='lower right')
plt.tight_layout()""",
    "md:## What nobody knows yet",
    """for c in corpus.claims(grade='open'):
    print(f"{c['id']}  {c['claim']}")""",
    "md:## What a claim rests on, and how it got its grade\n\nC14 was reworded on 28 November 2026 after the primary sources were read.",
    """c = corpus.claim('C14')
print(c['grade'].upper(), '-', c['claim'])
print()
for h in corpus.history('C14'):
    print(h['date'], '| was:', h.get('grade_before'), '|', h.get('claim_before'))
print()
for s in corpus.sources('C14'):
    print(s['id'], s['short'], '-', s['finding'])""",
    "md:## How much of the literature was actually read",
    """lit = corpus.to_frame('literature')
lit['status'] = lit['verified'].str.split(' ').str[0]
lit.groupby('status').size().sort_values(ascending=False)""",
    "md:## The research programme",
    """st = corpus.to_frame('studies')[['id','phase','title','cost','duration']]
st.sort_values(['phase','id'])""",
]

NB2 = [
    "md:# 2. The models against their measurements\n\nThe same equations run in the browser (`site_src/assets/js/lab/models.js`) and here (`labcore/`); "
    "`tests/test_parity.py` fails if the two disagree by more than one part in a million. The models compute physical and chemical state, never survival.",
    SETUP,
    "from labcore import cell, frog",
    "md:## Water leaving a wood frog liver cell during freezing\n\nParameters V01–V06, fitted to frozen wood frog liver by Barratt et al. (1998). "
    "At 2 °C/min the cell keeps close to equilibrium; at 5 °C/min it falls behind, the regime where intracellular ice becomes likely.",
    """fig, ax = plt.subplots(figsize=(6.5, 3.6))
p = cell.CellParams.preset('frog_liver')
for rate, col in [(2.0, '#1d5f73'), (5.0, '#a33a2a')]:
    r = cell.simulate(p, cell.Protocol(segments=[{'rate': rate, 'to': -20.0}]), record_every=0.05)
    ax.plot(r['T'], r['v_rel'], color=col, label=f'cell volume, {rate:g} °C/min')
ax.plot(r['T'], r['v_eq_rel'], '--', color='#888', label='equilibrium')
ax.invert_xaxis(); ax.set_xlabel('temperature (°C)'); ax.set_ylabel('V / V₀'); ax.legend(frameon=False, fontsize=8)
plt.tight_layout()""",
    "md:## The whole frog: ice and glucose at −2.5 °C\n\nCalibrated to the organ glucose concentrations of Storey & Storey (1986); "
    "`data/model_calibration.json` records the fit and its residual.",
    """fp = frog.FrogParams.calibrated(urea_mM=10.0, glycogen0=1000.0)
r = frog.simulate(fp, frog.FrogProtocol([{'temp': -2.5, 'hours': 48}]), record_every=0.25)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.4))
a1.plot(r['t'], [x * 100 for x in r['ice']], color='#1d5f73'); a1.set_xlabel('hours'); a1.set_ylabel('body water frozen (%)')
for organ, col in [('liver','#5f8a4a'),('blood','#a33a2a'),('heart','#b0612a'),('kidney','#1d5f73'),('periphery','#6e6e7a')]:
    a2.plot(r['t'], r[organ], label=organ, color=col)
a2.set_xlabel('hours'); a2.set_ylabel('glucose (fold over baseline)'); a2.legend(frameon=False, fontsize=8)
plt.tight_layout()""",
    """import json
cal = json.load(open(os.path.join(ROOT, 'data', 'model_calibration.json')))['frog']
pd_rows = [(k, cal['targets']['peak_glucose_24h'][k], round(cal['achieved']['glucose_24h'][k], 1)) for k in cal['targets']['peak_glucose_24h']]
import pandas as pd
pd.DataFrame(pd_rows, columns=['compartment', 'measured (Storey & Storey 1986)', 'model'])""",
    "md:The model reproduces the 24-hour organ concentrations closely, but it gets repeated freeze–thaw cycling wrong. "
    "That failure is documented in chapter 3 and chapter 14 rather than fitted away.",
]

NB3 = [
    "md:# 3. The Claude Science freezing engine\n\nA Stefan heat-transfer solver coupled to Kedem–Katchalsky membrane transport, built in Claude Science on "
    "28–29 November 2026. **Provisional**: it was validated against the founders' compendium, some of whose numbers are wrong (correction E46), "
    "and its membrane constants are literature ranges, not wood frog measurements. It never reports survival.",
    SETUP,
    """import json, pandas as pd
runs = json.load(open(os.path.join(ROOT, 'data', 'engine_runs.json')))
print(runs['meta']['status'])
pd.DataFrame(runs['items'])[['label','geometry','hold_c','nucleation','ice_pct','vmin','core_lag_c']]""",
    "md:## The five arms over time",
    """ts = pd.read_csv(os.path.join(ROOT, 'engines', 'claude_science', 'outputs', 'protocol_timeseries_every12.csv'))
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.5, 3.4))
for arm, g in ts.groupby('arm'):
    a1.plot(g['time_min'] / 60, g['ice_frac_of_water'] * 100, label=arm)
    a2.plot(g['time_min'] / 60, g['V_over_V0_core'], label=arm)
a1.set_xlabel('hours'); a1.set_ylabel('tissue water frozen (%)')
a2.set_xlabel('hours'); a2.set_ylabel('cell volume, V/V₀'); a2.axhline(0.4, ls=':', color='#a33a2a')
a2.legend(frameon=False, fontsize=7)
plt.tight_layout()""",
    "md:## Run one arm yourself\n\nA one-hour hold at −10 °C in a 300 µm slice takes a few seconds. Change the hold, the geometry or the cocktail and re-run.",
    """sys.path.insert(0, os.path.join(ROOT, 'engines', 'claude_science'))
import params_woodfrog as P, woodfrog_cryosim as W
proto = P.Protocol(name='notebook', T_hold=-10.0, T_nucleation=-1.5, ramp_C_per_min=-0.1, hold_hours=1.0,
                   solutes=P.mammalian_pf_solutes(c_3omg=0.20, peg_osm=0.015))
geom = P.Geometry(shape='slab', half_thickness_m=150e-6, n_nodes=21, h_surface=500.0)
r = W.run_simulation(proto, geom, P.ThermalParams(), P.CellParams(), dt_ramp_min=0.25, dt_hold_min=5.0)
print(f"freezing point {r.Tf0:.3f} °C · max ice {r.ice_mean.max()*100:.1f}% of water · min V/V0 {r.vol_core.min():.3f}")""",
]

NB4 = [
    "md:# 4. Live databases\n\nThe checks behind claims C35, C48, C50 and C57, as `scripts/live_checks.py` runs them. "
    "This notebook needs network access and is not executed in the repository; results change daily.",
    SETUP,
    """sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import live_checks as L
L.genome()""",
    "L.gbif(), L.inat()",
    """nsf = L.nsf()
print('ATP-Bio:', nsf['atp_bio'])
print('Active awards naming the frog or freeze tolerance:', len(nsf['naming_frog_or_freeze_tolerance']))
for a in nsf['active_relevant'][:15]:
    print(a['award'], a['ends'], a['title'][:90])""",
    """nih = L.nih()
for q, v in nih.items():
    print(v['total'], 'active —', q)""",
]


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, cells in [("01_corpus_tour", NB1), ("02_models", NB2), ("03_claude_science_engine", NB3), ("04_live_databases", NB4)]:
        nbf.write(nb(cells), os.path.join(OUT, f"{name}.ipynb"))
    print("notebooks written to", OUT)


if __name__ == "__main__":
    main()
