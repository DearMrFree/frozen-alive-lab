"""Calibrate the whole-frog glucose model to published measurements and write data/model_calibration.json.

Targets (all from the corpus, Verified):
  V09  Storey & Storey 1986 peak glucose: blood 257 umol/mL; liver 188, heart 140, kidney 74, leg muscle 28 umol/g
  V10  liver glucose half-time ~5 h
Fitted: k_gly_h, tau_sig_h, k_lb_h, k_heart_h, k_kidney_h, k_periphery_h, i_stop. Everything else stays at its documented value.

Run:  python scripts/calibrate_frog.py
"""
import json
import math
import os
import sys

import numpy as np
from scipy.optimize import least_squares

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from labcore import frog  # noqa: E402

TARGETS = {"blood": 257.0, "liver": 188.0, "heart": 140.0, "kidney": 74.0, "periphery": 28.0}
T_PEAK_H = 24.0
FREEZE = frog.FrogProtocol([{"temp": -2.5, "hours": 30}])
NAMES = ["k_gly_h", "tau_sig_h", "k_lb_h", "k_heart_h", "k_kidney_h", "k_periphery_h", "i_stop"]


def run(x, dt=0.02):
    p = frog.FrogParams(**dict(zip(NAMES, np.exp(x))))
    return frog.simulate(p, FREEZE, dt=dt, record_every=0.5)


def residuals(x):
    res = run(x)
    r = []
    for k, target in TARGETS.items():
        r.append(math.log(max(frog.value_at(res, k, T_PEAK_H), 1e-6) / target))
    # liver half-time: concentration at 5 h should be half of the 24 h value
    half = max(frog.value_at(res, "liver", 5.0), 1e-6) / max(frog.value_at(res, "liver", T_PEAK_H), 1e-6)
    r.append(2.0 * math.log(half / 0.5))
    return np.array(r)


def main():
    x0 = np.log([0.08, 8.0, 2.0, 1.0, 0.5, 0.1, 0.45])
    fit = least_squares(residuals, x0, bounds=(np.log([1e-3, 0.5, 1e-2, 1e-3, 1e-3, 1e-3, 0.15]), np.log([5.0, 72.0, 20.0, 20.0, 20.0, 20.0, 0.67])), xtol=1e-10, ftol=1e-10)
    params = dict(zip(NAMES, [float(v) for v in np.exp(fit.x)]))
    res = run(fit.x, dt=0.01)
    achieved = {k: frog.value_at(res, k, T_PEAK_H) for k in TARGETS}
    half = frog.value_at(res, "liver", 5.0) / frog.value_at(res, "liver", T_PEAK_H)

    # Out-of-sample qualitative check against Larson & Barnes 2016 (P25):
    # glucose after 3 freeze-thaw cycles + final freeze vs one continuous freeze of the same frozen time
    p = frog.FrogParams(**params)
    cyc = frog.simulate(p, frog.FrogProtocol.freeze_thaw_cycles(3, -2.5, 3.0, 12, 12, 24), dt=0.01)
    lin = frog.simulate(p, frog.FrogProtocol([{"temp": -2.5, "hours": 60}]), dt=0.01)
    ratio = {k: cyc[k][-1] / lin[k][-1] for k in ["liver", "heart", "periphery", "blood", "kidney"]}

    # Ice checks (V07, V08)
    ice_max = max(lin["ice"])
    t90 = next((t for t, i in zip(lin["t"], lin["ice"]) if i >= 0.9 * ice_max), None)

    out = {
        "frog": {
            "fitted": params,
            "targets": {"peak_glucose_24h": TARGETS, "liver_half_time_h": 5.0},
            "achieved": {"glucose_24h": achieved, "liver_fraction_at_5h": half},
            "residual_rms_log": float(np.sqrt(np.mean(fit.fun ** 2))),
            "checks": {
                "max_ice_fraction_at_-2.5C": ice_max,
                "hours_to_90pct_of_max_ice": t90,
                "glycogen_used_umol_per_g": lin["summary"]["glycogen_used"],
                "freeze_thaw_vs_linear_ratio": ratio,
                "larson_2016_reported_ratio": {"periphery (leg muscle)": 5.7, "heart": 5.4, "liver": 2.7},
            },
            "note": "Fitted to V09/V10 at 24 h of freezing at -2.5 C. Masses, water contents, i_stop, f_freezable and clearance are documented assumptions (Ch. 15).",
        }
    }
    path = os.path.join(ROOT, "data", "model_calibration.json")
    existing = {}
    if os.path.exists(path):
        existing = json.load(open(path))
    existing.update(out)
    json.dump(existing, open(path, "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
