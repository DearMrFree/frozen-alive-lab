"""Physical constants (SI unless noted). Shared with models.js — keep values identical."""

R = 8.314462618          # J/(mol K)
R_ATM_CM3 = 82.057366    # cm^3 atm/(mol K)
V_W = 18.015             # cm^3/mol, partial molar volume of water
M_W = 0.018015           # kg/mol, molar mass of water
DH_FUS = 6008.0          # J/mol, enthalpy of fusion of ice at 0 C
T0 = 273.15              # K, melting point of pure water
K_F = 1.86               # K kg/mol, cryoscopic constant of water (V28)
LATENT_J_PER_G = 334.0   # J/g, latent heat of fusion (V28)
KCAL = 4184.0            # J per kcal

UM3_PER_CM3 = 1e12       # 1 cm^3 = 1e12 um^3
KG_WATER_PER_UM3 = 1e-15 # 1 um^3 of water ~ 1e-15 kg

# 1 um/(min atm) expressed in m/(Pa s)
LP_UM_MIN_ATM_TO_SI = 1e-6 / (60.0 * 101325.0)   # = 1.6449e-13


def lp_si_to_um_min_atm(lp_si: float) -> float:
    """Convert hydraulic conductivity from m/(Pa s) to um/(min atm)."""
    return lp_si / LP_UM_MIN_ATM_TO_SI


def c_to_k(t_c: float) -> float:
    return t_c + T0


def k_to_c(t_k: float) -> float:
    return t_k - T0
