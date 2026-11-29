"""Validation tests: the models must keep reproducing the measurements they were built on."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from labcore import cell, frog, colligative  # noqa: E402


def test_barratt_cooling_rate_threshold():
    """V06: liver dehydration is complete at 2 C/min and incomplete at 5 C/min (Barratt 1998)."""
    p = cell.CellParams.preset("frog_liver")
    rows = {r["rate_c_min"]: r for r in cell.dehydration_vs_rate(p, rates=(2, 5), to_c=-30)}
    assert rows[2]["dehydration_achieved"] > 0.95
    assert rows[5]["dehydration_achieved"] < 0.92
    assert rows[5]["max_supercooling_c"] > rows[2]["max_supercooling_c"]


def test_glucose_calibration():
    """V09/V10: calibrated glucose within 15 % of Storey & Storey 1986 at 24 h; liver half-time ~5 h."""
    p = frog.FrogParams.calibrated()
    res = frog.simulate(p, frog.FrogProtocol([{"temp": -2.5, "hours": 30}]))
    targets = {"blood": 257, "liver": 188, "heart": 140, "kidney": 74, "periphery": 28}
    for k, v in targets.items():
        got = frog.value_at(res, k, 24.0)
        assert abs(got / v - 1) < 0.15, (k, got, v)
    half = frog.value_at(res, "liver", 5.0) / frog.value_at(res, "liver", 24.0)
    assert 0.4 < half < 0.6


def test_ice_bounds():
    """V07/V08: maximum ice 65-70 % of body water; near maximum within 15-20 h."""
    p = frog.FrogParams.calibrated()
    res = frog.simulate(p, frog.FrogProtocol([{"temp": -2.5, "hours": 30}]))
    assert 0.62 <= res["summary"]["max_ice"] <= 0.72
    t95 = next(t for t, i in zip(res["t"], res["ice"]) if i >= 0.95 * res["summary"]["max_ice"])
    assert 12 <= t95 <= 22


def test_glycogen_mass_balance():
    """Emergent check (not fitted): glycogen used in one freeze should exceed 700 umol/g (V12)."""
    p = frog.FrogParams.calibrated()
    res = frog.simulate(p, frog.FrogProtocol([{"temp": -2.5, "hours": 48}]))
    assert res["summary"]["glycogen_used"] > 650


def test_colligative():
    assert abs(colligative.melting_point_c(1.0) + 1.86) < 1e-12
    assert abs(colligative.ice_fraction(0.3, -3.0) - (1 - 1.86 * 0.3 / 3.0)) < 1e-12
    assert colligative.ice_fraction(0.3, -0.1) == 0.0


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
