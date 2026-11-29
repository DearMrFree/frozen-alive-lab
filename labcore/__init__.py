"""labcore — the computational core of the space.research.university virtual lab.

Every model here has a line-for-line twin in site_src/assets/js/lab/models.js so the
browser lab, the PDF figures, the REST server and the tests all compute the same numbers.

Modules
-------
constants    physical constants and unit conversions
cell         water transport of cells and tissue during freezing (Mazur 1963; Krogh geometry;
             parameters from Barratt et al. 1998 for wood frog liver)
frog         whole-frog ice formation and glucose mobilisation (calibrated to Storey 1985/1986)
colligative  freezing points, ice fractions and cryoprotectant arithmetic
benchmarks   published organ-preservation records used as validation targets

Nothing in labcore predicts survival or "viability". The models compute physical and
biochemical state variables that can be checked against measurements.
"""
from . import constants, cell, frog, colligative, benchmarks  # noqa: F401

__version__ = "1.0.0"
