"""Python labcore and the browser's models.js must compute the same numbers.

Run: python -m pytest tests  (or python tests/test_parity.py)
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from labcore import cell, frog  # noqa: E402

JS = os.path.join(ROOT, "site_src", "assets", "js", "lab", "models.js")
CAL = json.load(open(os.path.join(ROOT, "data", "model_calibration.json")))["frog"]["fitted"]

CELL_CASES = [
    ("frog_liver", {}, {"start_c": 0.0, "segments": [{"rate": 2.0, "to": -30.0}]}),
    ("frog_liver", {}, {"start_c": 0.0, "segments": [{"rate": 5.0, "to": -30.0}]}),
    ("frog_liver", {"cpa_osm": 0.25}, {"start_c": 0.0, "segments": [{"rate": 0.5, "to": -8.0}, {"hold": 30}]}),
    ("frog_liver", {"cpa_osm": 0.3, "ps_um_min": 0.05}, {"start_c": 0.0, "segments": [{"rate": 1.0, "to": -10.0}]}),
    ("human_hepatocyte", {}, {"start_c": 0.0, "segments": [{"rate": 10.0, "to": -40.0}]}),
]
FROG_CASES = [
    ({}, {"steps": [{"temp": -2.5, "hours": 48}]}),
    ({"urea_mM": 120.0}, {"steps": [{"temp": -6.0, "hours": 36}]}),
    ({}, frog.FrogProtocol.freeze_thaw_cycles(2, -2.5, 3.0, 12, 12, 12).__dict__),
]

NODE = r"""
const L = require(process.argv[1]);
const cases = JSON.parse(process.argv[2]);
const out = {cell: [], frog: []};
for (const [preset, over, proto] of cases.cell) {
  const r = L.simulateCell(L.cellParams(preset, over), proto, {});
  out.cell.push({summary: r.summary, v_rel: r.v_rel.filter((_, i) => i % 20 === 0)});
}
for (const [over, proto] of cases.frog) {
  const r = L.simulateFrog(L.frogParams(cases.cal, over), proto, {});
  out.frog.push({summary: r.summary, blood: r.blood.filter((_, i) => i % 20 === 0), ice: r.ice.filter((_, i) => i % 20 === 0)});
}
console.log(JSON.stringify(out));
"""


def run_node():
    payload = json.dumps({"cell": CELL_CASES, "frog": FROG_CASES, "cal": CAL})
    res = subprocess.run(["node", "-e", NODE, JS, payload], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def close(a, b, rel=1e-6, abs_=1e-9):
    return abs(a - b) <= max(abs_, rel * max(abs(a), abs(b)))


def test_parity():
    js = run_node()
    for (preset, over, proto), jr in zip(CELL_CASES, js["cell"]):
        pr = cell.simulate(cell.CellParams.preset(preset, **over), cell.Protocol(**proto))
        for k in ["final_v_rel", "dehydration_achieved", "max_supercooling_c"]:
            assert close(pr["summary"][k], jr["summary"][k]), (preset, over, k, pr["summary"][k], jr["summary"][k])
        for a, b in zip(pr["v_rel"][::20], jr["v_rel"]):
            assert close(a, b), (preset, a, b)
    for (over, proto), jr in zip(FROG_CASES, js["frog"]):
        pr = frog.simulate(frog.FrogParams.calibrated(**over), frog.FrogProtocol(**proto))
        assert close(pr["summary"]["max_ice"], jr["summary"]["max_ice"])
        for name in frog.COMPARTMENTS:
            assert close(pr["summary"]["peak_glucose"][name], jr["summary"]["peak_glucose"][name]), name
        for a, b in zip(pr["blood"][::20], jr["blood"]):
            assert close(a, b), ("blood", a, b)
    return True


if __name__ == "__main__":
    print("parity ok" if test_parity() else "parity FAILED")
