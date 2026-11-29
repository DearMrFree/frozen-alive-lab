"""
woodfrog_cryosim - coupled Stefan freezing + Kedem-Katchalsky membrane transport
================================================================================

A 1-D simulator for wood-frog-inspired tissue and organ freezing protocols.

Two physics layers, coupled one way (thermal -> osmotic):

1. STEFAN HEAT TRANSFER (enthalpy method, implicit)
   rho dH/dt = div(k(T) grad T)  on a slab / cylinder / sphere, Robin surface BC.
   Latent heat enters through the apparent heat capacity of a freezing-point-
   depressed solution (lever rule), so the mushy zone is resolved rather than
   tracked as a sharp front.  Supercooling is permitted: a control volume stays
   liquid below its equilibrium freezing point until it is nucleated, either by
   reaching the seeding temperature or by ice propagating from a neighbour.
   The latent-heat release on nucleation is applied as an enthalpy-conserving
   temperature jump, which reproduces the recalescence exotherm.

2. KEDEM-KATCHALSKY MEMBRANE TRANSPORT (one cell per control volume)
   dVw/dt   = -Lp(T) A RT  sum_j sigma_j (Ce_j - Ci_j)
   dNs_j/dt =  Ps_j(T) A (Ce_j - Ci_j) + (1 - sigma_j) Cbar_j dVw/dt
   Lp and Ps follow Arrhenius temperature dependence.  The extracellular
   solution is freeze-concentrated along the phase diagram: once ice is present,
   total extracellular osmolality is |T| / 1.86 osmol/kg, so every extracellular
   species is scaled by T / Tf0 (>= 1).

Units: SI inside the thermal solver; um / min / atm / osmol-L in the membrane
model (the two are converted at the interface).
"""
from __future__ import annotations

import numpy as np
from dataclasses import dataclass
from typing import List, Optional, Sequence
from scipy.optimize import brentq
from scipy.linalg import solve_banded

from params_woodfrog import (
    Solute, CellParams, ThermalParams, Geometry, Protocol,
    R_GAS_L_ATM, R_GAS_J, KELVIN, KF_WATER,
)

UM3_TO_L = 1e-15


# =============================================================================
# Phase behaviour of the freeze-concentrated solution
# =============================================================================
def freezing_point(solutes: Sequence[Solute]) -> float:
    """Equilibrium freezing point (degC) from total extracellular osmolality."""
    return -KF_WATER * sum(s.c_ext for s in solutes)


def ice_mass_fraction(T: np.ndarray, Tf0: float, th: ThermalParams) -> np.ndarray:
    """
    Ice mass per unit tissue mass at temperature T (degC), lever rule.
    Only the freezable part of tissue water, w*(1-b), can convert.
    """
    A = th.water_frac * (1.0 - th.bound_frac)
    T = np.asarray(T, dtype=float)
    out = np.zeros_like(T)
    frozen = T < Tf0
    out[frozen] = A * (1.0 - Tf0 / T[frozen])
    return np.clip(out, 0.0, A)


def enthalpy(T: np.ndarray, nucleated: np.ndarray, Tf0: float,
             th: ThermalParams) -> np.ndarray:
    """Volumetric enthalpy (J/m3) referenced to unfrozen tissue at 0 degC."""
    T = np.asarray(T, dtype=float)
    A = th.water_frac * (1.0 - th.bound_frac)
    H = th.rho * th.cp_unfrozen * T
    mush = nucleated & (T < Tf0)
    if np.any(mush):
        Tm = T[mush]
        sens = (th.cp_water - th.cp_ice) * A * ((Tm - Tf0) - Tf0 * np.log(Tm / Tf0))
        lat = th.L_fusion * A * (1.0 - Tf0 / Tm)
        H[mush] = th.rho * (th.cp_unfrozen * Tm - sens - lat)
    return H


def apparent_cp(T: np.ndarray, nucleated: np.ndarray, Tf0: float,
                th: ThermalParams) -> np.ndarray:
    """dH/dT (J/m3/K) - sensible plus latent contribution."""
    T = np.asarray(T, dtype=float)
    A = th.water_frac * (1.0 - th.bound_frac)
    c = np.full_like(T, th.rho * th.cp_unfrozen)
    mush = nucleated & (T < Tf0)
    if np.any(mush):
        Tm = T[mush]
        c[mush] = th.rho * (th.cp_unfrozen
                            - (th.cp_water - th.cp_ice) * A * (1.0 - Tf0 / Tm)
                            - th.L_fusion * A * Tf0 / Tm ** 2)
    return c


def conductivity(T: np.ndarray, nucleated: np.ndarray, Tf0: float,
                 th: ThermalParams) -> np.ndarray:
    A = th.water_frac * (1.0 - th.bound_frac)
    theta = np.where(nucleated, ice_mass_fraction(T, Tf0, th) / A, 0.0)
    return th.k_unfrozen + (th.k_frozen - th.k_unfrozen) * theta


# =============================================================================
# Thermal solver
# =============================================================================
class StefanSolver:
    """Implicit enthalpy-method conduction on a 1-D slab / cylinder / sphere."""

    def __init__(self, geom: Geometry, th: ThermalParams, Tf0: float,
                 T_init: float, allow_nucleation: bool = True,
                 T_nucleation: float = -1.5):
        self.geom, self.th, self.Tf0 = geom, th, Tf0
        self.allow_nucleation = allow_nucleation
        self.T_nuc = T_nucleation
        n, R, m = geom.n_nodes, geom.half_thickness_m, geom.m
        self.n, self.R, self.m = n, R, m
        self.dr = R / (n - 1)
        self.r = np.linspace(0.0, R, n)

        # finite-volume geometry: control volumes and interior face areas
        rf = np.concatenate(([0.0], 0.5 * (self.r[:-1] + self.r[1:]), [R]))
        self.vol = (rf[1:] ** (m + 1) - rf[:-1] ** (m + 1)) / (m + 1)
        self.face = rf[1:-1] ** m          # interior faces, i -> i+1
        self.area_out = R ** m

        self.T = np.full(n, float(T_init))
        self.nucleated = np.zeros(n, dtype=bool)

    # -- nucleation ----------------------------------------------------------
    def _recalesce(self, idx: int) -> None:
        """Enthalpy-conserving temperature jump when a supercooled node freezes."""
        Ts = self.T[idx]
        if Ts >= self.Tf0:
            return
        H_liq = self.th.rho * self.th.cp_unfrozen * Ts
        f = lambda t: float(enthalpy(np.array([t]), np.array([True]),
                                     self.Tf0, self.th)[0]) - H_liq
        lo, hi = Ts, self.Tf0 - 1e-9
        if f(lo) < 0 < f(hi):
            self.T[idx] = brentq(f, lo, hi, xtol=1e-9)
        else:
            self.T[idx] = self.Tf0

    def _check_nucleation(self) -> None:
        if not self.allow_nucleation:
            return
        seed = (~self.nucleated) & (self.T <= self.T_nuc)
        prop = np.zeros(self.n, dtype=bool)
        if self.nucleated.any():
            nb = np.zeros(self.n, dtype=bool)
            nb[:-1] |= self.nucleated[1:]
            nb[1:] |= self.nucleated[:-1]
            prop = (~self.nucleated) & nb & (self.T <= self.Tf0)
        for i in np.flatnonzero(seed | prop):
            self.nucleated[i] = True
            self._recalesce(int(i))

    # -- one implicit step ---------------------------------------------------
    def step(self, dt: float, T_bath: float, tol: float = 1e-8,
             maxit: int = 40) -> None:
        self._check_nucleation()
        th, Tf0 = self.th, self.Tf0
        H_old = enthalpy(self.T, self.nucleated, Tf0, th)
        T = self.T.copy()
        for _ in range(maxit):
            k = conductivity(T, self.nucleated, Tf0, th)
            kf = 2.0 * k[:-1] * k[1:] / (k[:-1] + k[1:])      # harmonic face value
            G = kf * self.face / self.dr                      # interior conductances
            U = self.area_out / (1.0 / self.geom.h_surface + 0.5 * self.dr / k[-1])

            H = enthalpy(T, self.nucleated, Tf0, th)
            cap = apparent_cp(T, self.nucleated, Tf0, th)

            F = self.vol * (H - H_old) / dt
            F[:-1] -= G * (T[1:] - T[:-1])
            F[1:] -= G * (T[:-1] - T[1:])
            F[-1] -= U * (T_bath - T[-1])

            lower = np.zeros(self.n); upper = np.zeros(self.n)
            diag = self.vol * cap / dt
            diag[:-1] += G; diag[1:] += G; diag[-1] += U
            upper[1:] = -G
            lower[:-1] = -G
            ab = np.vstack([np.concatenate(([0.0], upper[1:])),
                            diag,
                            np.concatenate((lower[:-1], [0.0]))])
            dT = solve_banded((1, 1), ab, -F)
            T += dT
            if np.max(np.abs(dT)) < tol:
                break
        self.T = T
        self._check_nucleation()

    # -- diagnostics ---------------------------------------------------------
    def ice_fraction_of_water(self) -> np.ndarray:
        x = np.where(self.nucleated,
                     ice_mass_fraction(self.T, self.Tf0, self.th), 0.0)
        return x / self.th.water_frac

    def mean_ice_fraction(self) -> float:
        w = self.vol / self.vol.sum()
        return float(np.sum(w * self.ice_fraction_of_water()))


# =============================================================================
# Kedem-Katchalsky cell population
# =============================================================================
class KKCells:
    """One osmotically active cell per thermal control volume."""

    def __init__(self, solutes: List[Solute], cell: CellParams, n: int):
        self.sol, self.cell, self.n = list(solutes), cell, n
        self.Vw0 = cell.V0 * (1.0 - cell.vb_frac)
        self.Vb = cell.V0 * cell.vb_frac
        self.Vw = np.full(n, self.Vw0)
        self.perm = np.array([s.permeating for s in self.sol])
        self.sigma = np.array([s.sigma for s in self.sol])
        self.Ps_ref = np.array([s.Ps_ref for s in self.sol])
        self.Ea_Ps = np.array([s.Ea_Ps for s in self.sol])
        # intracellular amounts, mol, shape (n, n_solute)
        self.Ni = np.outer(np.ones(n),
                           np.array([s.c_int for s in self.sol])) * self.Vw0 * UM3_TO_L
        self.c_ext0 = np.array([s.c_ext for s in self.sol])
        self.lysed = np.zeros(n, dtype=bool)   # V/V0 above cell.lysis_vol_frac

    # -- Arrhenius -----------------------------------------------------------
    def _Lp(self, Tk: np.ndarray) -> np.ndarray:
        c = self.cell
        return c.Lp_ref * np.exp(-c.Ea_Lp / R_GAS_J * (1.0 / Tk - 1.0 / c.T_ref))

    def _Ps(self, Tk: np.ndarray) -> np.ndarray:
        return self.Ps_ref[None, :] * np.exp(
            -self.Ea_Ps[None, :] / R_GAS_J * (1.0 / Tk[:, None] - 1.0 / self.cell.T_ref))

    # -- derivatives ---------------------------------------------------------
    def _deriv(self, Vw, Ni, Ce, Tk):
        A, c = self.cell.area, self.cell
        Vw_safe = np.maximum(Vw, 1e-4 * self.Vw0)
        Ci = Ni / (Vw_safe[:, None] * UM3_TO_L)
        dC = Ce - Ci
        dVw = -self._Lp(Tk) * A * R_GAS_L_ATM * Tk * np.sum(self.sigma[None, :] * dC, axis=1)
        Ps = self._Ps(Tk) * self.perm[None, :]
        Cbar = 0.5 * (Ce + Ci)
        dNi = (Ps * A * dC * UM3_TO_L
               + (1.0 - self.sigma)[None, :] * Cbar * dVw[:, None] * UM3_TO_L)
        dNi *= self.perm[None, :]
        return dVw, dNi

    def _timescales(self, Ce, Tk):
        """
        Linearised osmotic relaxation times.  The instantaneous flux vanishes at
        equilibrium while the Jacobian does not, so step size must be set from
        the relaxation time, not from |dVw/dt|.

          tau_water  = Vw / (Lp A R T  sum_j sigma_j Ci_j)
          tau_solute = Vw / (Ps_j A)
        """
        A = self.cell.area
        Vw = np.maximum(self.Vw, 1e-3 * self.Vw0)
        Ci = self.Ni / (Vw[:, None] * UM3_TO_L)
        denom = self._Lp(Tk) * A * R_GAS_L_ATM * Tk * (
            np.sum(self.sigma[None, :] * Ci, axis=1) + np.sum(self.sigma * Ce[0]) + 1e-9)
        tau_w = np.min(Vw / denom)
        Ps = self._Ps(Tk) * self.perm[None, :]
        tau_s = np.min(Vw[:, None] / (Ps * A + 1e-12))
        return float(min(tau_w, tau_s))

    def step(self, dt_min: float, Ce: np.ndarray, T_C: np.ndarray,
             max_sub: int = 200000, safety: float = 0.1) -> None:
        """Advance dt_min minutes with RK4 sub-stepping at `safety` x tau."""
        Tk = np.asarray(T_C, dtype=float) + KELVIN
        tau = self._timescales(Ce, Tk)
        n_sub = int(min(max_sub, max(1, np.ceil(dt_min / (safety * tau)))))
        h = dt_min / n_sub
        V_lysis_water = (self.cell.lysis_vol_frac - self.cell.vb_frac) * self.cell.V0
        for _ in range(n_sub):
            k1v, k1n = self._deriv(self.Vw, self.Ni, Ce, Tk)
            k2v, k2n = self._deriv(self.Vw + 0.5 * h * k1v, self.Ni + 0.5 * h * k1n, Ce, Tk)
            k3v, k3n = self._deriv(self.Vw + 0.5 * h * k2v, self.Ni + 0.5 * h * k2n, Ce, Tk)
            k4v, k4n = self._deriv(self.Vw + h * k3v, self.Ni + h * k3n, Ce, Tk)
            self.Vw = self.Vw + h / 6.0 * (k1v + 2 * k2v + 2 * k3v + k4v)
            self.Ni = self.Ni + h / 6.0 * (k1n + 2 * k2n + 2 * k3n + k4n)
            self.Vw = np.maximum(self.Vw, 1e-4 * self.Vw0)
            self.Ni = np.maximum(self.Ni, 0.0)
            # Osmotic lysis: past the rupture volume the membrane fails, the cell
            # stops acting as an osmometer and its state is held fixed thereafter.
            self.lysed |= self.rel_volume >= self.cell.lysis_vol_frac
            if self.lysed.any():
                self.Vw[self.lysed] = V_lysis_water

    @property
    def rel_volume(self) -> np.ndarray:
        return (self.Vw + self.Vb) / self.cell.V0


# =============================================================================
# Extracellular composition along the phase diagram
# =============================================================================
def extracellular(c_ext_now: np.ndarray, T_C: np.ndarray,
                  nucleated: np.ndarray, Tf0: float) -> np.ndarray:
    """
    Freeze-concentration: with ice present and T < Tf0 the residual solution sits
    on the liquidus, where total osmolality is |T| / KF_WATER.  Every species is
    therefore scaled by T / Tf0 (>= 1).  Supercooled (not nucleated) volumes keep
    their loaded composition.
    """
    scale = np.ones_like(np.asarray(T_C, dtype=float))
    conc = nucleated & (T_C < Tf0)
    scale[conc] = np.asarray(T_C)[conc] / Tf0
    return scale[:, None] * c_ext_now[None, :]


# =============================================================================
# Driver
# =============================================================================
@dataclass
class SimResult:
    name: str
    t_min: np.ndarray
    T_bath: np.ndarray
    T_core: np.ndarray
    T_surface: np.ndarray
    ice_mean: np.ndarray
    ice_core: np.ndarray
    vol_core: np.ndarray
    vol_surface: np.ndarray
    vol_min_field: np.ndarray       # min over time, per node
    osm_ext_core: np.ndarray
    Tf0: float
    r_m: np.ndarray
    stage: np.ndarray               # 0 load, 1 ramp, 2 hold, 3 rewarm


def _schedule(p: Protocol):
    """Bath temperature schedule -> list of (duration_min, T_start, T_end, stage)."""
    segs = [(p.load_minutes, p.T_load, p.T_load, 0)]
    dT = p.T_hold - p.T_load
    segs.append((abs(dT / p.ramp_C_per_min), p.T_load, p.T_hold, 1))
    segs.append((p.hold_hours * 60.0, p.T_hold, p.T_hold, 2))
    segs.append((abs((p.T_final - p.T_hold) / p.rewarm_C_per_min), p.T_hold, p.T_final, 3))
    return segs


def run_simulation(protocol: Protocol, geom: Geometry, th: ThermalParams,
                   cell: CellParams, dt_ramp_min: float = 0.25,
                   dt_hold_min: float = 5.0, record_every: int = 1) -> SimResult:
    sol = protocol.solutes
    Tf0 = freezing_point(sol)
    solver = StefanSolver(geom, th, Tf0, T_init=protocol.T_load,
                          allow_nucleation=protocol.allow_nucleation,
                          T_nucleation=protocol.T_nucleation)
    cells = KKCells(sol, cell, geom.n_nodes)
    c_target = np.array([s.c_ext for s in sol])
    c_start = np.array([s.c_int if s.permeating else s.c_ext for s in sol])
    # species absent at t=0 (CPA) are added stepwise; native species start loaded
    is_cpa = np.array([(s.c_ext > 0) and (s.c_int == 0) and s.name != "salts"
                       for s in sol])
    c_now = np.where(is_cpa, 0.0, c_target)

    rec = {k: [] for k in ["t", "Tb", "Tc", "Ts", "im", "ic", "vc", "vs", "oe", "st"]}
    vol_min = np.full(geom.n_nodes, np.inf)
    t = 0.0
    step_i = 0
    for dur, Ta, Tb, stage in _schedule(protocol):
        dt = dt_hold_min if stage == 2 else dt_ramp_min
        nsteps = max(1, int(np.ceil(dur / dt)))
        dt = dur / nsteps
        for s_i in range(nsteps):
            frac = (s_i + 1) / nsteps
            T_bath = Ta + (Tb - Ta) * frac
            if stage == 0 and protocol.n_load_steps > 0:
                k = min(protocol.n_load_steps,
                        int(np.floor(frac * protocol.n_load_steps)) + 1)
                c_now = np.where(is_cpa, c_target * k / protocol.n_load_steps, c_target)
            solver.step(dt * 60.0, T_bath)
            Ce = extracellular(c_now, solver.T, solver.nucleated, Tf0)
            cells.step(dt, Ce, solver.T)
            t += dt
            vol_min = np.minimum(vol_min, cells.rel_volume)
            if step_i % record_every == 0:
                rv = cells.rel_volume
                rec["t"].append(t); rec["Tb"].append(T_bath)
                rec["Tc"].append(solver.T[0]); rec["Ts"].append(solver.T[-1])
                rec["im"].append(solver.mean_ice_fraction())
                rec["ic"].append(solver.ice_fraction_of_water()[0])
                rec["vc"].append(rv[0]); rec["vs"].append(rv[-1])
                rec["oe"].append(float(Ce[0].sum())); rec["st"].append(stage)
            step_i += 1

    a = {k: np.asarray(v) for k, v in rec.items()}
    return SimResult(protocol.name, a["t"], a["Tb"], a["Tc"], a["Ts"], a["im"],
                     a["ic"], a["vc"], a["vs"], vol_min, a["oe"], Tf0, solver.r, a["st"])


# =============================================================================
# Validation helper: ice-formation kinetics of a whole frog
# =============================================================================
def frog_ice_kinetics(h_surface: float, hold_C: float, mass_g: float,
                      hours: float, th: ThermalParams, cell: CellParams,
                      solutes: List[Solute], T_nuc: float = -0.6,
                      n_nodes: int = 25, dt_min: float = 0.5):
    """Freeze a sphere of tissue of the given mass; return (t_h, ice_fraction)."""
    V_m3 = (mass_g * 1e-3) / th.rho
    R = (3.0 * V_m3 / (4.0 * np.pi)) ** (1.0 / 3.0)
    geom = Geometry(shape="sphere", half_thickness_m=R, n_nodes=n_nodes,
                    h_surface=h_surface)
    Tf0 = freezing_point(solutes)
    solver = StefanSolver(geom, th, Tf0, T_init=4.0, allow_nucleation=True,
                          T_nucleation=T_nuc)
    cells = KKCells(solutes, cell, n_nodes)
    c_now = np.array([s.c_ext for s in solutes])
    nsteps = int(hours * 60.0 / dt_min)
    t, ice, Tc, vc = [], [], [], []
    for i in range(nsteps):
        solver.step(dt_min * 60.0, hold_C)
        Ce = extracellular(c_now, solver.T, solver.nucleated, Tf0)
        cells.step(dt_min, Ce, solver.T)
        t.append((i + 1) * dt_min / 60.0)
        ice.append(solver.mean_ice_fraction())
        Tc.append(solver.T[0])
        vc.append(cells.rel_volume[0])
    return (np.asarray(t), np.asarray(ice), np.asarray(Tc), np.asarray(vc), R)
