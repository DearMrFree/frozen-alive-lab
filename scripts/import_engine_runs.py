#!/usr/bin/env python3
"""Write data/engine_runs.json from engines/claude_science/outputs/.

The engine takes about two minutes, so the build reads its recorded outputs rather than
re-running it. Re-run the engine, then this script, whenever a parameter changes.
"""
import csv
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "engines", "claude_science", "outputs")


def rows(name):
    with open(os.path.join(OUT, name), newline="") as f:
        return list(csv.DictReader(f))


def num(v):
    try:
        return round(float(v), 4)
    except (TypeError, ValueError):
        return v


metrics = {}
with open(os.path.join(OUT, "validation_metrics.csv"), newline="") as f:
    for k, v in csv.reader(f):
        metrics[k] = num(v)

arms = []
for r in rows("protocol_summary.csv"):
    arms.append(dict(
        id=f"A{len(arms) + 1}", label=r["arm"], geometry=r["geometry"],
        half_thickness_mm=num(r["half_thickness_mm"]), hold_c=num(r["T_hold_C"]),
        nucleation=r["nucleation_allowed"] == "True", tf0_c=num(r["Tf0_C"]),
        ice_pct=round(100 * float(r["ice_frac_of_water_max"]), 1),
        osm_max=num(r["osm_ext_max_osmol_L"]), vmin=num(r["Vmin_core_rel"]),
        hours_below_threshold=num(r["hours_below_lethal"]),
        core_lag_c=num(r["max_core_bath_lag_C"]), v_end=num(r["V_end_rel"])))

sweep = [dict(fold=num(r["glucose_surge_fold"]), tf0_c=num(r["Tf0_C"]),
              ice_pct=round(100 * float(r["ice_frac_of_body_water_at_-3C"]), 1))
         for r in rows("validation_glucose_sweep.csv")]

doc = {
    "meta": {
        "updated": "2026-11-28",
        "engine": "Stefan heat transfer + Kedem-Katchalsky membrane transport (engines/claude_science)",
        "origin": "Built in Claude Science on the founders' machine, 28-29 Nov 2026; re-run in this repository on 28 Nov 2026 with identical outputs to 15 significant figures.",
        "status": "Provisional. Validation targets come from the founders' compendium, some of which are wrong or unsourced (E46); membrane and thermal constants are literature ranges, not wood frog measurements.",
        "note": "Model predictions under provisional parameters. 'Hours below threshold' uses an assumed shrinkage threshold of V/V0 = 0.4 and is not a survival estimate.",
    },
    "calibration": metrics,
    "glucose_sweep": sweep,
    "items": arms,
}
with open(os.path.join(ROOT, "data", "engine_runs.json"), "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, indent=1)
print(f"engine_runs.json: {len(arms)} arms, {len(sweep)} sweep points")
