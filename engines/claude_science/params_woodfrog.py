"""
Parameter set for the wood frog Kedem-Katchalsky + Stefan freezing simulator.

Every entry carries a SOURCE tag:

  [COMPENDIUM]  value taken from "American Wood Frog Master Research, Protocol &
                Stanford Collaborator Compendium V2.docx" (this project).
  [PROVISIONAL] not present in the compendium; standard cryobiology literature
                value, chosen by cell/tissue analogy.  Override freely - these
                are the only numbers in the model that are not the user's own.

Unit conventions
----------------
Thermal solver : SI  (m, s, degC, W/m/K, J/kg/K, kg/m3)
Membrane model : cryobiology convention (um, min, atm, osmol/L)
                 Lp [um / (min . atm)],  Ps [um / min]
"""
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Tuple

R_GAS_L_ATM = 0.0820574      # L.atm/(mol.K)
R_GAS_J = 8.314462           # J/(mol.K)
KELVIN = 273.15
KF_WATER = 1.86              # molal freezing point depression constant, degC/osmol


# ----------------------------------------------------------------------------
# Solutes
# ----------------------------------------------------------------------------
@dataclass
class Solute:
    """One osmolyte.  `permeating=False` -> contributes osmotically only."""
    name: str
    c_ext: float             # extracellular concentration before freezing, osmol/L
    c_int: float             # intracellular concentration before freezing, osmol/L
    permeating: bool
    sigma: float = 1.0       # reflection coefficient (1 = fully impermeant)
    Ps_ref: float = 0.0      # permeability at T_ref, um/min
    Ea_Ps: float = 0.0       # activation energy, J/mol
    source: str = ""


def baseline_solutes_frog() -> List[Solute]:
    """Winter-conditioned wood frog: amphibian saline + urea + glucose surge."""
    return [
        # [PROVISIONAL] amphibian plasma is ~230-250 mOsm of largely impermeant salt
        Solute("salts", 0.235, 0.235, False, 1.0,
               source="[PROVISIONAL] amphibian Ringer osmolality"),
        # [COMPENDIUM] "elevate plasma and tissue urea (~90-100 mM in northern populations)"
        Solute("urea", 0.095, 0.095, True, 0.85, Ps_ref=2.0, Ea_Ps=50e3,
               source="[COMPENDIUM] urea 90-100 mM; [PROVISIONAL] Ps, Ea, sigma"),
        # [COMPENDIUM] "plasma glucose climbs 40- to 60-fold" from a ~5 mM baseline
        Solute("glucose", 0.250, 0.030, True, 0.90, Ps_ref=0.45, Ea_Ps=60e3,
               source="[COMPENDIUM] 40-60x surge; [PROVISIONAL] Ps, Ea, sigma"),
    ]


def mammalian_pf_solutes(c_3omg: float = 0.20, peg_osm: float = 0.015,
                         c_glycerol: float = 0.0) -> List[Solute]:
    """
    Mammalian partial-freezing / supercooling cocktail.
    [COMPENDIUM] Tessier 2022 and Ozgur 2024 arms: Snomax INP + 3-OMG + 10% PEG
    (+ glycerol); Berendsen 2014 SZNF: 3-OMG + 35 kDa PEG.
    """
    s = [
        Solute("salts", 0.290, 0.290, False, 1.0,
               source="[PROVISIONAL] UW/HTK base osmolality"),
        # 3-O-methyl-D-glucose: GLUT-transported, slowly permeating
        Solute("3-OMG", c_3omg, 0.0, True, 0.90, Ps_ref=0.20, Ea_Ps=60e3,
               source="[COMPENDIUM] 3-OMG arm; [PROVISIONAL] Ps, Ea, sigma"),
        # 35 kDa PEG is strictly extracellular
        Solute("PEG", peg_osm, 0.0, False, 1.0,
               source="[COMPENDIUM] 10% PEG (Ozgur 2024); [PROVISIONAL] osmolality"),
    ]
    if c_glycerol > 0:
        s.append(Solute("glycerol", c_glycerol, 0.0, True, 0.85,
                        Ps_ref=1.2, Ea_Ps=55e3,
                        source="[COMPENDIUM] glycerol arm; [PROVISIONAL] Ps, Ea"))
    return s


# ----------------------------------------------------------------------------
# Membrane / cell
# ----------------------------------------------------------------------------
@dataclass
class CellParams:
    """Kedem-Katchalsky membrane and cell-geometry parameters."""
    Lp_ref: float = 0.20          # [PROVISIONAL] um/(min.atm) at T_ref; AQP-rich
    Ea_Lp: float = 55e3           # [PROVISIONAL] J/mol
    T_ref: float = 293.15         # K, reference for the Arrhenius terms
    radius0: float = 10.0         # [PROVISIONAL] um, isolated-cell equivalent radius
    vb_frac: float = 0.30         # [PROVISIONAL] osmotically inactive volume fraction
    lethal_vol_frac: float = 0.40 # [PROVISIONAL] V/V0 below which shrinkage is lethal
    lysis_vol_frac: float = 1.50  # [PROVISIONAL] V/V0 above which the membrane ruptures
    source: str = "[PROVISIONAL] hepatocyte / renal-tubule cryobiology ranges"

    @property
    def V0(self) -> float:        # um3
        return 4.0 / 3.0 * 3.141592653589793 * self.radius0 ** 3

    @property
    def area(self) -> float:      # um2
        return 4.0 * 3.141592653589793 * self.radius0 ** 2


# ----------------------------------------------------------------------------
# Tissue thermal properties  (Stefan problem)
# ----------------------------------------------------------------------------
@dataclass
class ThermalParams:
    rho: float = 1050.0           # [PROVISIONAL] kg/m3
    water_frac: float = 0.76      # [PROVISIONAL] kg water / kg tissue
    bound_frac: float = 0.03      # [PROVISIONAL] non-freezable fraction of tissue water
    cp_dry: float = 1600.0        # [PROVISIONAL] J/kg/K, non-water tissue solids
    cp_water: float = 4186.0      # J/kg/K
    cp_ice: float = 2050.0        # J/kg/K
    L_fusion: float = 334000.0    # J/kg of water frozen
    k_unfrozen: float = 0.52      # [PROVISIONAL] W/m/K, soft tissue
    k_frozen: float = 2.0         # [PROVISIONAL] W/m/K, fully frozen tissue
    source: str = "[PROVISIONAL] standard soft-tissue / ice thermal tables"

    @property
    def cp_unfrozen(self) -> float:
        return self.water_frac * self.cp_water + (1 - self.water_frac) * self.cp_dry


# ----------------------------------------------------------------------------
# Geometry
# ----------------------------------------------------------------------------
@dataclass
class Geometry:
    """1-D conduction domain.  shape: 'slab' | 'cylinder' | 'sphere'."""
    shape: str = "slab"
    half_thickness_m: float = 150e-6   # [COMPENDIUM] 250-500 um slices -> 300 um slab
    n_nodes: int = 41
    h_surface: float = 500.0           # [PROVISIONAL] W/m2/K surface conductance

    @property
    def m(self) -> int:
        return {"slab": 0, "cylinder": 1, "sphere": 2}[self.shape]


# ----------------------------------------------------------------------------
# Cooling protocol
# ----------------------------------------------------------------------------
@dataclass
class Protocol:
    """
    Bath-temperature schedule, following the compendium's collection SOP:
    stepwise CPA loading at 4 degC -> ramp -> controlled nucleation
    -> ramp to hold -> hold -> controlled rewarming.
    """
    name: str = "partial_freezing_-15C"
    T_load: float = 4.0               # [COMPENDIUM] "Load cryoprotectants stepwise at 4 degC"
    load_minutes: float = 60.0        # [COMPENDIUM] stepwise equilibration
    n_load_steps: int = 3             # [COMPENDIUM] "stepwise"
    T_nucleation: float = -1.5        # [COMPENDIUM] "controlled extracellular ice
                                      #   nucleation at -0.5 to -2.0 degC"
    ramp_C_per_min: float = -0.1      # [COMPENDIUM] "logged linear ramp -0.1 to -1.0 degC/min"
    T_hold: float = -15.0             # [COMPENDIUM] PF -10 to -15 degC; SZNF -6 degC;
                                      #   frog limit -18.18 degC
    hold_hours: float = 24.0
    rewarm_C_per_min: float = 0.5     # [COMPENDIUM] "Rewarm gradually"
    T_final: float = 4.0
    allow_nucleation: bool = True     # False -> supercooled / isochoric, no ice
    solutes: List[Solute] = field(default_factory=mammalian_pf_solutes)


# ----------------------------------------------------------------------------
# Compendium observables used as validation targets (not as fitted inputs)
# ----------------------------------------------------------------------------
COMPENDIUM_TARGETS: Dict[str, object] = {
    "frog_mass_g": 14.0,                       # "laboratory studies at -3 degC on 14 g frogs"
    "frog_hold_C": -3.0,
    "ice_halftime_h": 6.5,                     # "half-time ~6.5 hours"
    "ice_rate_pct_per_h": 2.0,                 # "linear rate ~2% per hour"
    "ice_plateau_frac": (0.65, 0.70),          # "65-70% of total body water"
    "ice_time_to_max_h": 24.0,                 # "maximal ice formation takes ~24 hours"
    "body_fluid_freezing_point_C": -0.5,       # "freezing point of body fluids (-0.5 degC)"
    "subarctic_limit_C": -18.18,
    "nucleation_window_C": (-0.5, -2.0),
    "ramp_window_C_per_min": (-0.1, -1.0),
    "slice_thickness_um": (250.0, 500.0),
    "urea_mM": (90.0, 100.0),
    "glucose_surge_fold": (40.0, 60.0),
    "edema_pct_PF_vs_optimized": (51.4, 10.3), # Ozgur 2024, 10% PEG + 20 min acclimation
    "Fr10_grain_reduction_pct_at_30uM": 40.0,
}


def parameter_report() -> str:
    """Flat text listing of every parameter with its source tag."""
    lines = ["PARAMETER PROVENANCE", "=" * 72]
    for label, obj in [("CellParams", CellParams()), ("ThermalParams", ThermalParams()),
                       ("Geometry", Geometry()), ("Protocol", Protocol())]:
        lines.append(f"\n[{label}]")
        for k, v in asdict(obj).items():
            if k == "solutes":
                continue
            lines.append(f"  {k:24s} = {v}")
    lines.append("\n[Solutes - wood frog baseline]")
    for s in baseline_solutes_frog():
        lines.append(f"  {s.name:10s} ext={s.c_ext:.3f} int={s.c_int:.3f} "
                     f"perm={s.permeating} sigma={s.sigma} Ps={s.Ps_ref}  {s.source}")
    lines.append("\n[Solutes - mammalian partial-freezing cocktail]")
    for s in mammalian_pf_solutes():
        lines.append(f"  {s.name:10s} ext={s.c_ext:.3f} int={s.c_int:.3f} "
                     f"perm={s.permeating} sigma={s.sigma} Ps={s.Ps_ref}  {s.source}")
    lines.append("\n[Compendium validation targets]")
    for k, v in COMPENDIUM_TARGETS.items():
        lines.append(f"  {k:36s} = {v}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(parameter_report())
