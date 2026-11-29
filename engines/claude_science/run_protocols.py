"""
run_protocols.py - calibration and protocol sweep for the wood frog simulator.

Stage 1  Validation against the compendium's own observables
         - equilibrium ice fraction at -3 degC across the 40-60x glucose surge
         - surface conductance h calibrated to the 6.5 h ice half-time of a 14 g
           frog, then checked against the 24 h plateau of 65-70% of body water
Stage 2  Five protocol arms (slice-scale and organ-scale)
Outputs  parameter_provenance.txt, validation_frog.csv, protocol_summary.csv,
         protocol_timeseries.csv

Run:  python run_protocols.py
"""
import os
import sys
import numpy as np
import pandas as pd
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "outputs")
os.makedirs(OUT, exist_ok=True)
import params_woodfrog as P
import woodfrog_cryosim as W

TH, CELL = P.ThermalParams(), P.CellParams()
TGT = P.COMPENDIUM_TARGETS


# ---------------------------------------------------------------- stage 1 ----
def frog_solutes(glucose_fold: float):
    s = P.baseline_solutes_frog()
    for x in s:
        if x.name == "glucose":
            x.c_ext = 0.005 * glucose_fold      # 5 mM baseline x surge factor
    return s


def glucose_sweep():
    folds = np.arange(40.0, 61.0, 2.5)
    out = []
    for f in folds:
        s = frog_solutes(f)
        tf = W.freezing_point(s)
        ice = float(W.ice_mass_fraction(np.array([TGT["frog_hold_C"]]), tf, TH)[0]
                    / TH.water_frac)
        out.append((f, tf, ice))
    return pd.DataFrame(out, columns=["glucose_surge_fold", "Tf0_C",
                                      "ice_frac_of_body_water_at_-3C"])


def calibrate_h(solutes, ice_eq):
    def halftime(h_surf):
        t, ice, _, _, _ = W.frog_ice_kinetics(
            h_surf, TGT["frog_hold_C"], TGT["frog_mass_g"], 20.0, TH, CELL,
            solutes, T_nuc=-0.6, dt_min=1.0)
        return float(np.interp(0.5 * ice_eq, ice, t))
    return brentq(lambda hh: halftime(hh) - TGT["ice_halftime_h"], 6.0, 25.0,
                  xtol=0.02)


def stage1():
    sweep = glucose_sweep()
    sol = frog_solutes(40.0)                    # low end of the compendium range
    tf = W.freezing_point(sol)
    ice_eq = float(W.ice_mass_fraction(np.array([TGT["frog_hold_C"]]), tf, TH)[0]
                   / TH.water_frac)
    h_fit = calibrate_h(sol, ice_eq)
    t, ice, Tc, vc, R = W.frog_ice_kinetics(h_fit, TGT["frog_hold_C"],
                                            TGT["frog_mass_g"], 30.0, TH, CELL,
                                            sol, T_nuc=-0.6, dt_min=0.5)
    val = pd.DataFrame(dict(time_h=t, ice_frac_of_body_water=ice,
                            T_core_C=Tc, V_over_V0_core=vc))
    metrics = dict(
        sphere_radius_cm=R * 100, h_surface_W_m2K=h_fit, Tf0_C=tf,
        ice_eq_at_hold=ice_eq,
        halftime_h=float(np.interp(0.5 * ice_eq, ice, t)),
        ice_at_24h=float(np.interp(TGT["ice_time_to_max_h"], t, ice)),
        mean_rate_0_24h_pct_per_h=100 * float(np.interp(24, t, ice)) / 24.0,
        min_cell_volume_rel=float(vc.min()))
    return sweep, val, metrics


# ---------------------------------------------------------------- stage 2 ----
SLAB = P.Geometry(shape="slab", half_thickness_m=150e-6, n_nodes=21, h_surface=500.0)
KIDNEY = P.Geometry(shape="sphere", half_thickness_m=5e-3, n_nodes=31, h_surface=150.0)


def protocol_arms(frog_sol):
    return [
        ("Supercooled -6 C (SZNF)",
         P.Protocol(name="SZNF -6 C", T_hold=-6.0, allow_nucleation=False,
                    ramp_C_per_min=-0.1, hold_hours=24.0,
                    solutes=P.mammalian_pf_solutes(c_3omg=0.20, peg_osm=0.015)), SLAB),
        ("Partial freezing -10 C",
         P.Protocol(name="PF -10 C", T_hold=-10.0, T_nucleation=-1.5,
                    ramp_C_per_min=-0.1, hold_hours=24.0,
                    solutes=P.mammalian_pf_solutes(c_3omg=0.20, peg_osm=0.015)), SLAB),
        ("Optimized PF -15 C (10% PEG)",
         P.Protocol(name="PF -15 C", T_hold=-15.0, T_nucleation=-1.5,
                    ramp_C_per_min=-0.1, hold_hours=24.0,
                    solutes=P.mammalian_pf_solutes(c_3omg=0.20, peg_osm=0.030,
                                                   c_glycerol=0.10)), SLAB),
        ("Frog cocktail -18.18 C",
         P.Protocol(name="Frog -18.18 C", T_hold=TGT["subarctic_limit_C"],
                    T_nucleation=-0.6, ramp_C_per_min=-0.1, hold_hours=24.0,
                    solutes=frog_sol), SLAB),
        ("Intact kidney -15 C",
         P.Protocol(name="Kidney -15 C", T_hold=-15.0, T_nucleation=-1.5,
                    ramp_C_per_min=-0.1, hold_hours=24.0,
                    solutes=P.mammalian_pf_solutes(c_3omg=0.20, peg_osm=0.030,
                                                   c_glycerol=0.10)), KIDNEY),
    ]


def stage2(frog_sol):
    rows, series = [], []
    for label, proto, geom in protocol_arms(frog_sol):
        r = W.run_simulation(proto, geom, TH, CELL, dt_ramp_min=0.25, dt_hold_min=5.0)
        dt = np.gradient(r.t_min)
        below = r.vol_core < CELL.lethal_vol_frac
        ramp = r.stage == 1
        dTs = np.diff(r.T_surface[ramp])
        froze = r.ice_mean[ramp] > 0
        rows.append(dict(
            arm=label, geometry=geom.shape,
            half_thickness_mm=geom.half_thickness_m * 1e3,
            T_hold_C=proto.T_hold, nucleation_allowed=proto.allow_nucleation,
            Tf0_C=r.Tf0,
            ice_frac_of_water_max=float(r.ice_mean.max()),
            osm_ext_max_osmol_L=float(r.osm_ext_core.max()),
            Vmin_core_rel=float(r.vol_core.min()),
            Vmin_anywhere_rel=float(r.vol_min_field.min()),
            hours_below_lethal=float(dt[below].sum() / 60.0),
            max_core_bath_lag_C=float(np.max(np.abs(r.T_core - r.T_bath))),
            recalescence_jump_C=float(dTs.max()) if dTs.size else np.nan,
            t_nucleation_min=float(r.t_min[ramp][np.argmax(froze)]) if froze.any() else np.nan,
            V_end_rel=float(r.vol_core[-1])))
        series.append(pd.DataFrame(dict(
            arm=label, time_min=r.t_min, T_bath_C=r.T_bath, T_core_C=r.T_core,
            T_surface_C=r.T_surface, ice_frac_of_water=r.ice_mean,
            osm_ext_osmol_L=r.osm_ext_core, V_over_V0_core=r.vol_core,
            V_over_V0_surface=r.vol_surface, stage=r.stage)))
    return pd.DataFrame(rows), pd.concat(series, ignore_index=True)


def main():
    with open(os.path.join(OUT, "parameter_provenance.txt"), "w") as fh:
        fh.write(P.parameter_report() + "\n")
    sweep, val, metrics = stage1()
    sweep.to_csv(os.path.join(OUT, "validation_glucose_sweep.csv"), index=False)
    val.to_csv(os.path.join(OUT, "validation_frog.csv"), index=False)
    pd.Series(metrics).to_csv(os.path.join(OUT, "validation_metrics.csv"), header=False)
    print("CALIBRATION")
    for k, v in metrics.items():
        print(f"  {k:28s} {v:10.4f}")
    summary, ts = stage2(frog_solutes(40.0))
    summary.to_csv(os.path.join(OUT, "protocol_summary.csv"), index=False)
    ts.to_csv(os.path.join(OUT, "protocol_timeseries.csv"), index=False)
    print("\nPROTOCOL ARMS")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
