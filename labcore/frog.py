"""Whole-frog freezing: ice accumulation, circulation arrest and glucose mobilisation.

A deliberately small compartment model. It is calibrated to measured numbers where they exist
and every other number is labelled an assumption, so readers can see exactly what is data and
what is scaffolding.

State (t in hours)
------------------
I      ice, as a fraction of total body water
G      liver glycogen remaining (umol glucose-equivalents per g liver)
C_L, C_B, C_H, C_K, C_P   glucose in liver, blood, heart, kidney, periphery (umol per g wet mass;
                          blood per mL). "Periphery" lumps skeletal muscle and other soft tissue.

Equations
---------
Ice:      dI/dt = k (I_eq - I),  k = k_freeze if I_eq > I else k_melt
          I_eq  = f_freezable * max(0, 1 - K_f * osm_body / (-T))   when frozen and T < Tm
          osm_body = base solutes + urea + mean glucose (osmol per kg body water)
Flow:     perf = max(0, 1 - I / i_stop)       circulation slows as ice forms and stops at i_stop
Liver:    dG/dt = -k_gly * G * s(t)   s(t) = exp(-(t - t_nuc)/tau_sig), reset at every nucleation event
          dC_L/dt = k_gly * G * s(t) - J_LB      (freezing triggers glycogenolysis; the signal fades)
Exchange: J_LB = k_LB * perf * (C_L/phi_L - C_B/phi_B)
          J_i  = k_i  * perf * (C_B/phi_B - C_i/phi_i)     i = heart, kidney, periphery
Blood:    dC_B/dt = J_LB * m_L/m_B - sum_i J_i * m_i/m_B
Thaw:     once all ice is gone, glucose returns toward baseline at k_clear

Calibration targets: Storey & Storey 1986 peak glucose (V09) and the 5 h half-time of liver
accumulation (V10); time to maximum ice 15-20 h (V08); maximum ice 65-70 % of body water (V07).
Out-of-sample check: repeated freeze-thaw cycles raise glucose most in heart and muscle and least
in liver (Larson & Barnes 2016, P25).
"""
from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional

from .constants import K_F

COMPARTMENTS = ["liver", "blood", "heart", "kidney", "periphery"]

_CAL_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "model_calibration.json")


def _load_calibration() -> Dict[str, float]:
    try:
        with open(_CAL_PATH, encoding="utf-8") as f:
            return json.load(f)["frog"]["fitted"]
    except (OSError, KeyError, ValueError):
        return {}


@dataclass
class FrogParams:
    # ice formation
    k_freeze_h: float = 0.171      # 1/h; ~95 % of maximum ice by ~17.5 h (V08: 15-20 h)
    k_melt_h: float = 1.0          # 1/h; assumption
    f_freezable: float = 0.90      # fraction of body water that can freeze; assumption chosen so max ice = 65-70 % (V07)
    t_nuc_c: float = -0.5          # inoculative nucleation threshold; assumption
    base_osm: float = 0.25         # osmol/kg, non-cryoprotectant body solutes; assumption
    urea_mM: float = 10.0          # late-summer/temperate plasma urea (V14, V16)
    # circulation
    i_stop: float = 0.45           # ice fraction at which circulation stops; assumption (heart beats early in freezing, P08)
    # glycogen and glucose
    glycogen0: float = 1000.0      # umol/g liver; V12 reports >700 consumed; V2 compendium (unverified) 150-180 mg/g = 925-1110
    k_gly_h: float = 0.08          # 1/h; fitted
    tau_sig_h: float = 8.0         # h; decay of the freezing-triggered glycogenolytic signal after each nucleation; fitted
    k_lb_h: float = 2.0            # fitted
    k_heart_h: float = 1.0         # fitted
    k_kidney_h: float = 0.5        # fitted
    k_periphery_h: float = 0.1     # fitted
    k_clear_h: float = 0.02        # 1/h after thaw; assumption
    base_glucose: float = 1.0      # umol/g in unfrozen frogs; assumption (low mM)
    # anatomy (fractions of body mass) and tissue water contents; assumptions documented in Ch. 15
    m_liver: float = 0.07
    m_blood: float = 0.05
    m_heart: float = 0.003
    m_kidney: float = 0.005
    m_periphery: float = 0.80
    phi_liver: float = 0.60      # glycogen-loaded winter liver holds less water; assumption
    phi_blood: float = 0.90
    phi_heart: float = 0.80
    phi_kidney: float = 0.80
    phi_periphery: float = 0.78

    @classmethod
    def calibrated(cls, **over) -> "FrogParams":
        p = cls()
        for k, v in _load_calibration().items():
            if hasattr(p, k):
                setattr(p, k, v)
        for k, v in over.items():
            setattr(p, k, v)
        return p


@dataclass
class FrogProtocol:
    """Body-temperature programme as constant-temperature steps: [{"temp": C, "hours": h}, ...]."""
    steps: List[dict] = field(default_factory=lambda: [{"temp": -2.5, "hours": 48}])

    @staticmethod
    def freeze_thaw_cycles(n_cycles=3, freeze_c=-2.5, thaw_c=3.0, freeze_h=12, thaw_h=12, final_h=24):
        steps = []
        for _ in range(n_cycles):
            steps += [{"temp": freeze_c, "hours": freeze_h}, {"temp": thaw_c, "hours": thaw_h}]
        steps.append({"temp": freeze_c, "hours": final_h})
        return FrogProtocol(steps)


def ice_equilibrium(p: FrogParams, t_c: float, osm: float) -> float:
    if t_c >= 0:
        return 0.0
    return p.f_freezable * max(0.0, 1.0 - K_F * osm / (-t_c))


def simulate(p: FrogParams, proto: FrogProtocol, dt: float = 0.01, record_every: float = 0.25) -> dict:
    masses = [p.m_liver, p.m_blood, p.m_heart, p.m_kidney, p.m_periphery]
    phis = [p.phi_liver, p.phi_blood, p.phi_heart, p.phi_kidney, p.phi_periphery]
    water_mass = sum(m * f for m, f in zip(masses, phis))
    t_total = sum(float(s["hours"]) for s in proto.steps)

    def temp_at(t):
        acc = 0.0
        for s in proto.steps:
            acc += float(s["hours"])
            if t < acc - 1e-12:
                return float(s["temp"])
        return float(proto.steps[-1]["temp"])

    def osm_body(c):
        mean_glc = sum(ci * m for ci, m in zip(c, masses)) / water_mass   # umol/g water = mmol/kg
        return p.base_osm + (p.urea_mM + mean_glc) / 1000.0

    flags = {"frozen": False, "t_nuc": None}

    def deriv(t, y):
        ice, gly = y[0], y[1]
        c = y[2:]
        t_c = temp_at(t)
        osm = osm_body(c)
        tm = -K_F * osm
        frozen = flags["frozen"] or (t_c <= p.t_nuc_c)
        i_eq = ice_equilibrium(p, t_c, osm) if (frozen and t_c < tm) else 0.0
        k = p.k_freeze_h if i_eq > ice else p.k_melt_h
        d_ice = k * (i_eq - ice)
        perf = max(0.0, 1.0 - ice / p.i_stop)
        active = ice > 1e-3
        sig = math.exp(-(t - flags["t_nuc"]) / p.tau_sig_h) if flags["t_nuc"] is not None else 0.0
        prod = p.k_gly_h * gly * sig if active else 0.0
        d_gly = -prod
        cl, cb, ch, ck, cp = c
        j_lb = p.k_lb_h * perf * (cl / p.phi_liver - cb / p.phi_blood)
        j_h = p.k_heart_h * perf * (cb / p.phi_blood - ch / p.phi_heart)
        j_k = p.k_kidney_h * perf * (cb / p.phi_blood - ck / p.phi_kidney)
        j_p = p.k_periphery_h * perf * (cb / p.phi_blood - cp / p.phi_periphery)
        d_cl = prod - j_lb
        d_cb = (j_lb * p.m_liver - j_h * p.m_heart - j_k * p.m_kidney - j_p * p.m_periphery) / p.m_blood
        dc = [d_cl, d_cb, j_h, j_k, j_p]
        if not active and not frozen:
            dc = [dci - p.k_clear_h * (ci - p.base_glucose) for dci, ci in zip(dc, c)]
        return [d_ice, d_gly] + dc

    y = [0.0, p.glycogen0] + [p.base_glucose] * 5
    out = {"t": [], "T": [], "ice": [], "perf": [], "glycogen": [], "tm": []}
    for name in COMPARTMENTS:
        out[name] = []
    t = 0.0
    next_rec = 0.0

    def record():
        c = y[2:]
        out["t"].append(round(t, 6))
        out["T"].append(temp_at(min(t, t_total - 1e-9)))
        out["ice"].append(y[0])
        out["perf"].append(max(0.0, 1.0 - y[0] / p.i_stop))
        out["glycogen"].append(y[1])
        out["tm"].append(-K_F * osm_body(c))
        for name, ci in zip(COMPARTMENTS, c):
            out[name].append(ci)

    # step size: keep RK4 well inside its stability region for the fastest exchange rate
    k_fast = max(p.k_lb_h / p.phi_liver, p.k_lb_h * p.m_liver / (p.m_blood * p.phi_blood),
                 p.k_heart_h / p.phi_heart, p.k_kidney_h / p.phi_kidney, p.k_periphery_h / p.phi_periphery,
                 (p.k_heart_h * p.m_heart + p.k_kidney_h * p.m_kidney + p.k_periphery_h * p.m_periphery) / (p.m_blood * p.phi_blood),
                 p.k_melt_h, p.k_freeze_h)
    dt = min(dt, 0.5 / k_fast)

    while True:
        t_c = temp_at(t)
        if t_c <= p.t_nuc_c and not flags["frozen"]:
            flags["frozen"] = True
            flags["t_nuc"] = t
        if flags["frozen"] and t_c > 0 and y[0] < 1e-4:
            flags["frozen"] = False
        if t >= next_rec - 1e-12:
            record()
            next_rec += record_every
        if t >= t_total - 1e-12:
            break
        h = min(dt, t_total - t)
        k1 = deriv(t, y)
        k2 = deriv(t + h / 2, [a + h / 2 * b for a, b in zip(y, k1)])
        k3 = deriv(t + h / 2, [a + h / 2 * b for a, b in zip(y, k2)])
        k4 = deriv(t + h, [a + h * b for a, b in zip(y, k3)])
        y = [a + h / 6 * (b1 + 2 * b2 + 2 * b3 + b4) for a, b1, b2, b3, b4 in zip(y, k1, k2, k3, k4)]
        y[0] = min(max(y[0], 0.0), 1.0)
        y = [y[0]] + [max(v, 0.0) for v in y[1:]]
        t += h
    record()
    peak = {name: max(out[name]) for name in COMPARTMENTS}
    out["summary"] = {
        "max_ice": max(out["ice"]),
        "glycogen_used": p.glycogen0 - min(out["glycogen"]),
        "peak_glucose": peak,
        "hours": t_total,
    }
    out["params"] = asdict(p)
    return out


def value_at(res: dict, key: str, hour: float) -> float:
    ts = res["t"]
    best = min(range(len(ts)), key=lambda i: abs(ts[i] - hour))
    return res[key][best]
