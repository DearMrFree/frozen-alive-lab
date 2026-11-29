"""Water (and optional solute) transport of cells during freezing.

Model
-----
Mazur (1963) water efflux, written in time rather than temperature so that holds and
arbitrary cooling protocols are allowed:

    dVw/dt = -Lp(T) * A * (R T / v_w) * [ln a_in - ln a_out]        (um^3/min)

    Lp(T)  = Lpg * exp[-(E_Lp / R) (1/T - 1/T_ref)]                 (Arrhenius)
    ln a_in  = ln( n_w / (n_w + n_s + n_cpa) )                      (ideal solution)
    ln a_out = (DH_fus / R) (1/T0 - 1/T)  once extracellular ice is present (liquidus)

Optional two-parameter extension (Kedem-Katchalsky without solvent drag):

    dn_cpa/dt = Ps(T) * A * (C_out - C_in)

Ps for glucose and urea has never been measured in any wood frog cell (gap V29); the default
is Ps = 0, i.e. the cryoprotectant is loaded before freezing and stays put while ice forms.

Geometry
--------
"krogh": lumped Krogh cylinder for liver tissue (Barratt et al. 1998; Rubinsky & Pegg 1988).
         Water leaves cells across the sinusoid surface; A/V_cell = 2 r_v / (r_k^2 - r_v^2).
"sphere": an isolated cell of diameter d.

Integration is fixed-step RK4 with a step rule identical to models.js.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional

from .constants import R, R_ATM_CM3, V_W, DH_FUS, T0, K_F, KCAL, UM3_PER_CM3, KG_WATER_PER_UM3

PRESETS: Dict[str, dict] = {
    # Barratt, Devireddy, Storey & Bischof 1998 (corpus V01-V06, P63)
    "frog_liver": {
        "label": "Wood frog liver tissue (Barratt et al. 1998, Krogh geometry)",
        "lpg": 1.76, "e_lp_kcal": 75.5, "vb_frac": 0.40, "t_ref_c": 0.0,
        "geometry": "krogh", "r_v_um": 18.4, "r_k_um": 32.0, "d_um": 16.0,
        "iso_osm": 0.24,
        "sources": {"lpg": "V01", "e_lp_kcal": "V02", "vb_frac": "V03", "r_v_um": "V05",
                    "r_k_um": "V05 (half of 64 um spacing)", "iso_osm": "assumption: amphibian plasma ~0.24 osmol/kg"},
    },
    # Isolated human hepatocyte for translation comparisons (V25). Geometry and Vb assumed.
    "human_hepatocyte": {
        "label": "Isolated human hepatocyte (V25; geometry and Vb assumed)",
        "lpg": 0.9727, "e_lp_kcal": 240000.0 / KCAL, "vb_frac": 0.35, "t_ref_c": 0.0,
        "geometry": "sphere", "d_um": 22.0, "r_v_um": 0.0, "r_k_um": 0.0,
        "iso_osm": 0.29,
        "sources": {"lpg": "V25 (1.6e-13 m/(Pa s))", "e_lp_kcal": "V25 (2.4e5 J/mol)",
                    "vb_frac": "assumption", "d_um": "assumption", "t_ref_c": "assumption: reference 0 C",
                    "iso_osm": "standard human plasma"},
    },
}


@dataclass
class CellParams:
    lpg: float = 1.76            # um/(min atm) at t_ref
    e_lp_kcal: float = 75.5      # kcal/mol
    vb_frac: float = 0.40        # osmotically inactive fraction of isotonic volume
    t_ref_c: float = 0.0
    geometry: str = "krogh"      # "krogh" or "sphere"
    r_v_um: float = 18.4
    r_k_um: float = 32.0
    d_um: float = 16.0
    iso_osm: float = 0.24        # osmol/kg, isotonic intracellular osmolality (non-permeating)
    cpa_osm: float = 0.0         # osmol/kg of permeating cryoprotectant loaded before cooling
    ps_um_min: float = 0.0       # solute permeability during freezing (gap V29)
    e_ps_kcal: float = 15.0      # activation energy for Ps (only used if ps > 0)
    t_nuc_c: Optional[float] = None  # extracellular nucleation temperature; default = melting point - 1 K
    iif_window_c: float = -15.0  # supercooling counted only while T is above this (frog-relevant range)

    @classmethod
    def preset(cls, name: str, **over) -> "CellParams":
        p = {k: v for k, v in PRESETS[name].items() if k in cls.__dataclass_fields__}
        p.update(over)
        return cls(**p)


@dataclass
class Protocol:
    """Temperature programme. Segments are applied in order.

    {"rate": B, "to": T_c}   cool (or warm) at B C/min to T_c
    {"hold": minutes}        hold at the current temperature
    """
    start_c: float = 0.0
    segments: List[dict] = field(default_factory=lambda: [{"rate": 2.0, "to": -40.0}])


def geometry(p: CellParams):
    """Return (V0, A) in um^3 and um^2 for one cell (or per unit cell volume for Krogh)."""
    if p.geometry == "krogh":
        v0 = 1000.0  # reference cellular volume (um^3); only ratios matter
        a_per_v = 2.0 * p.r_v_um / (p.r_k_um ** 2 - p.r_v_um ** 2)
        return v0, a_per_v * v0
    r = p.d_um / 2.0
    return (4.0 / 3.0) * math.pi * r ** 3, 4.0 * math.pi * r ** 2


def lp_at(p: CellParams, t_k: float) -> float:
    e = p.e_lp_kcal * KCAL
    return p.lpg * math.exp(-(e / R) * (1.0 / t_k - 1.0 / (p.t_ref_c + T0)))


def ps_at(p: CellParams, t_k: float) -> float:
    if p.ps_um_min <= 0:
        return 0.0
    e = p.e_ps_kcal * KCAL
    return p.ps_um_min * math.exp(-(e / R) * (1.0 / t_k - 1.0 / (p.t_ref_c + T0)))


def ln_a_liquidus(t_k: float) -> float:
    """ln water activity of a solution in equilibrium with ice at T (ideal, constant DH)."""
    return (DH_FUS / R) * (1.0 / T0 - 1.0 / t_k)


def melting_point_from_ln_a(ln_a: float) -> float:
    """Temperature (K) at which a solution with water activity a is in equilibrium with ice."""
    return 1.0 / (1.0 / T0 - R * ln_a / DH_FUS)


def simulate(p: CellParams, proto: Protocol, dt_max: float = 0.01, record_every: float = 0.25) -> dict:
    """Run the transport model. Returns dict of arrays plus summary metrics."""
    v0, area = geometry(p)
    vb = p.vb_frac * v0
    vw0 = v0 - vb
    kgw0 = vw0 * KG_WATER_PER_UM3
    n_s = p.iso_osm * kgw0                     # osmol of non-permeating solute
    n_c0 = p.cpa_osm * kgw0                     # osmol of cryoprotectant (pre-equilibrated)
    vbar_um3 = V_W * UM3_PER_CM3                # um^3/mol
    total_ext_osm = p.iso_osm + p.cpa_osm
    tm_ext_c = -K_F * total_ext_osm
    t_nuc_c = p.t_nuc_c if p.t_nuc_c is not None else tm_ext_c - 1.0
    cpa_share = (p.cpa_osm / total_ext_osm) if total_ext_osm > 0 else 0.0
    ln_a_iso = math.log((vw0 / vbar_um3) / (vw0 / vbar_um3 + n_s + n_c0))

    # build piecewise temperature programme: list of (t_start, t_end, T_start, rate)
    pieces = []
    t, temp = 0.0, proto.start_c
    for seg in proto.segments:
        if "hold" in seg:
            dur = float(seg["hold"])
            pieces.append((t, t + dur, temp, 0.0))
            t += dur
        else:
            rate = abs(float(seg["rate"]))
            to = float(seg["to"])
            sign = -1.0 if to < temp else 1.0
            dur = abs(to - temp) / rate if rate > 0 else 0.0
            pieces.append((t, t + dur, temp, sign * rate))
            t += dur
            temp = to
    t_total = t

    def temp_at(tt: float) -> float:
        for (a, b, t_s, r) in pieces:
            if tt <= b + 1e-12:
                return t_s + r * (tt - a)
        a, b, t_s, r = pieces[-1]
        return t_s + r * (b - a)

    state = {"nucleated": False}

    def deriv(tt: float, vw: float, nc: float):
        t_c = temp_at(tt)
        t_k = t_c + T0
        nucleated = state["nucleated"] or (t_c <= t_nuc_c)
        ln_a_out = ln_a_liquidus(t_k) if nucleated else ln_a_iso
        if nucleated and ln_a_out > ln_a_iso:   # above the solution melting point: no ice
            ln_a_out = ln_a_iso
        n_w = vw / vbar_um3
        ln_a_in = math.log(n_w / (n_w + n_s + nc))
        drive_atm = (R_ATM_CM3 * t_k / V_W) * (ln_a_in - ln_a_out)
        dvw = -lp_at(p, t_k) * area * drive_atm
        dnc = 0.0
        if p.ps_um_min > 0:
            pi_out = -ln_a_out / 0.018015      # osmol/kg, ideal dilute
            c_out = cpa_share * pi_out * KG_WATER_PER_UM3   # osmol per um^3 water
            c_in = nc / vw
            dnc = ps_at(p, t_k) * area * (c_out - c_in)
        return dvw, dnc

    out = {"t": [], "T": [], "v_rel": [], "v_eq_rel": [], "supercool": [], "lp": []}
    vw, nc = vw0, n_c0
    tt = 0.0
    next_rec = 0.0
    max_sc, t_at_max_sc = 0.0, None

    def record():
        t_c = temp_at(tt)
        t_k = t_c + T0
        n_w = vw / vbar_um3
        ln_a_in = math.log(n_w / (n_w + n_s + nc))
        tm_in_c = melting_point_from_ln_a(ln_a_in) - T0
        nucleated = state["nucleated"]
        if nucleated:
            ln_a_out = min(ln_a_liquidus(t_k), ln_a_iso)
            a = math.exp(ln_a_out)
            n_w_eq = a * (n_s + nc) / (1.0 - a)
            v_eq = vb + n_w_eq * vbar_um3
        else:
            v_eq = vb + vw0
        sc = max(0.0, tm_in_c - t_c) if nucleated else 0.0
        out["t"].append(round(tt, 6))
        out["T"].append(t_c)
        out["v_rel"].append((vb + vw) / v0)
        out["v_eq_rel"].append(min(1.0, v_eq / v0))
        out["supercool"].append(sc)
        out["lp"].append(lp_at(p, t_k))

    while True:
        if temp_at(tt) <= t_nuc_c:
            state["nucleated"] = True
        if tt >= next_rec - 1e-12:
            record()
            next_rec += record_every
        if tt >= t_total - 1e-12:
            break
        t_c = temp_at(tt)
        rate = 0.0
        for (a, b, t_s, r) in pieces:
            if a - 1e-12 <= tt < b - 1e-12:
                rate = abs(r)
                break
        dt = dt_max if rate == 0 else min(dt_max, 0.02 / rate)
        dt = min(dt, t_total - tt)
        k1 = deriv(tt, vw, nc)
        k2 = deriv(tt + dt / 2, vw + dt / 2 * k1[0], nc + dt / 2 * k1[1])
        k3 = deriv(tt + dt / 2, vw + dt / 2 * k2[0], nc + dt / 2 * k2[1])
        k4 = deriv(tt + dt, vw + dt * k3[0], nc + dt * k3[1])
        vw += dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        nc += dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        vw = max(vw, 1e-6 * vw0)
        nc = max(nc, 0.0)
        tt += dt
        if state["nucleated"]:
            t_c_now = temp_at(tt)
            if t_c_now >= p.iif_window_c - 1e-9:
                n_w_now = vw / vbar_um3
                tm_now = melting_point_from_ln_a(math.log(n_w_now / (n_w_now + n_s + nc))) - T0
                sc_now = tm_now - t_c_now
                if sc_now > max_sc:
                    max_sc, t_at_max_sc = sc_now, t_c_now
    record()

    # summary: how much of the possible dehydration happened by the end
    v_end, v_eq_end = out["v_rel"][-1], out["v_eq_rel"][-1]
    possible = 1.0 - v_eq_end
    achieved = (1.0 - v_end) / possible if possible > 1e-9 else 1.0
    risk = "low" if max_sc < 2 else ("moderate" if max_sc < 8 else "high")
    out["summary"] = {
        "t_nuc_c": t_nuc_c,
        "tm_ext_c": tm_ext_c,
        "final_v_rel": v_end,
        "final_v_eq_rel": v_eq_end,
        "dehydration_achieved": achieved,
        "max_supercooling_c": max_sc,
        "t_at_max_supercooling_c": t_at_max_sc,
        "iif_risk_heuristic": risk,
        "iif_window_c": p.iif_window_c,
        "note": "IIF risk is a heuristic from the largest intracellular supercooling between nucleation and the window temperature (<2 C low, 2-8 moderate, >8 high); not a validated probability.",
    }
    out["params"] = asdict(p)
    return out


def dehydration_vs_rate(p: CellParams, rates=(0.5, 1, 2, 5, 10, 20), to_c=-30.0) -> List[dict]:
    """Validation helper for V06: fraction of possible dehydration achieved by `to_c`."""
    rows = []
    for b in rates:
        res = simulate(p, Protocol(start_c=0.0, segments=[{"rate": b, "to": to_c}]), record_every=1.0)
        s = res["summary"]
        rows.append({"rate_c_min": b, "dehydration_achieved": s["dehydration_achieved"],
                     "final_v_rel": s["final_v_rel"], "max_supercooling_c": s["max_supercooling_c"]})
    return rows
