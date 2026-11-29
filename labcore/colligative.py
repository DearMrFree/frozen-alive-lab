"""Freezing-point and ice-fraction arithmetic (ideal-solution approximations).

These relations are exact only for dilute ideal solutions. Above roughly 1 osmol/kg real
solutions deviate; the lab flags results in that range.
"""
from .constants import K_F, LATENT_J_PER_G

SOLUTES = {
    # osmotic coefficient ~1 assumed; molar masses for mass/volume conversions
    "glucose": {"mw": 180.16, "i": 1.0},
    "urea": {"mw": 60.06, "i": 1.0},
    "glycerol": {"mw": 92.09, "i": 1.0},
    "nacl": {"mw": 58.44, "i": 1.86},   # effective van 't Hoff factor in physiological range
}


def melting_point_c(osm_per_kg: float) -> float:
    """Melting (equilibrium freezing) point of a solution, deg C."""
    return -K_F * osm_per_kg


def ice_fraction(osm_per_kg: float, t_c: float, unfreezable: float = 0.0) -> float:
    """Fraction of the (freezable) water that is ice at equilibrium at temperature t_c."""
    if t_c >= melting_point_c(osm_per_kg):
        return 0.0
    return (1.0 - unfreezable) * max(0.0, 1.0 - K_F * osm_per_kg / (-t_c))


def residual_concentration(osm_per_kg: float, t_c: float) -> float:
    """Osmolality of the unfrozen fraction at temperature t_c (freeze concentration)."""
    if t_c >= melting_point_c(osm_per_kg):
        return osm_per_kg
    return -t_c / K_F


def latent_heat_released(water_g: float, ice_fraction_value: float) -> float:
    """Joules released when the given fraction of water freezes."""
    return water_g * ice_fraction_value * LATENT_J_PER_G


def plasma_scenarios():
    """Worked scenarios used in Ch. 2, 6 and 15 (values from the corpus)."""
    base = 0.24
    return [
        {"label": "Temperate frog, unfrozen (urea ~10 mM)", "osm": base + 0.010},
        {"label": "Alaska frog, winter, hydrated (urea 85.5 mM + ~75 mOsm unknown solute)", "osm": base + 0.0855 + 0.075},
        {"label": "Alaska frog, winter, dry (urea 186.9 mM + ~75 mOsm)", "osm": base + 0.1869 + 0.075},
        {"label": "Frozen frog blood, peak glucose 257 mM (Storey 1986)", "osm": base + 0.010 + 0.257},
        {"label": "Liver fluid with 2.1 M cryoprotectant (Costanzo 2015)", "osm": base + 2.1},
    ]
