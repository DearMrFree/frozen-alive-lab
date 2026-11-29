"""Published preservation records used as validation targets (corpus V27 and the Literature file).

Durations are the storage times reported in each paper, in hours. "outcome" states what was
actually demonstrated, because a 10-day simulated transplant is not a 10-day transplant.
"""

BENCHMARKS = [
    {"id": "frog", "label": "Wood frog, whole body, in the wild", "system": "Lithobates sylvaticus (Alaska)",
     "method": "Natural freeze tolerance", "temp_c": -6.3, "hours": 193 * 24,
     "outcome": "100 % survival after 193 ± 11 days frozen (n = 18); field minima to −18.1 °C", "ref": "P19"},
    {"id": "scs_heart", "label": "Human heart, static cold storage (clinical practice)", "system": "Human heart",
     "method": "Static cold storage", "temp_c": 4.0, "hours": 6,
     "outcome": "Typical clinical limit ~4–6 h (founders' compendium; general practice)", "ref": "", "verified": "Not re-checked"},
    {"id": "berendsen", "label": "Rat liver supercooled", "system": "Rat liver", "method": "Supercooling (3-OMG + PEG)",
     "temp_c": -6.0, "hours": 96, "outcome": "All 3-day recipients survived; ~58 % survival with 4-day livers", "ref": "P21"},
    {"id": "devries", "label": "Human liver supercooled", "system": "Human liver (discarded)", "method": "Supercooling",
     "temp_c": -4.0, "hours": 27, "outcome": "Ex vivo life extended by 27 h; assessed by perfusion, not transplant", "ref": "P35"},
    {"id": "que", "label": "Mouse heart supercooled", "system": "Mouse heart", "method": "Supercooling",
     "temp_c": -8.0, "hours": 144, "outcome": "Graft revival after 144 h; long-term survival after 96 h", "ref": "P37"},
    {"id": "tessier", "label": "Rat liver partially frozen", "system": "Rat liver", "method": "Partial freezing",
     "temp_c": -15.0, "hours": 120, "outcome": "Up to 5 days at −10 to −15 °C; recovery tested by perfusion", "ref": "P43"},
    {"id": "ozgur", "label": "Rat liver partially frozen (optimised)", "system": "Rat liver", "method": "Partial freezing",
     "temp_c": -15.0, "hours": 240, "outcome": "10 days; judged by a 2-h simulated transplant (n = 3), not a transplant", "ref": "P53"},
    {"id": "botea", "label": "Pig liver isochoric supercooling", "system": "Pig liver", "method": "Isochoric supercooling",
     "temp_c": -2.0, "hours": 48, "outcome": "Held 48 h without ice; no transplant", "ref": "P45"},
    {"id": "powellpalm", "label": "Human cardiac microtissue isochoric", "system": "Engineered human heart tissue",
     "method": "Isochoric supercooling", "temp_c": None, "hours": 72, "outcome": "Revived after 1–3 days", "ref": "P39"},
    {"id": "filz", "label": "Rat hindlimb supercooled", "system": "Rat hindlimb (VCA)", "method": "Supercooling",
     "temp_c": None, "hours": 48, "outcome": "Orthotopic transplant after 48 h", "ref": "P54", "verified": "Not re-checked"},
    {"id": "han", "label": "Rat kidney vitrified + nanowarmed", "system": "Rat kidney", "method": "Vitrification + nanowarming",
     "temp_c": None, "hours": 100 * 24, "outcome": "Stored up to 100 days; life-sustaining transplant", "ref": "P44"},
]

# temp_c is None where the corpus does not record the storage temperature; see the paper.
for b in BENCHMARKS:
    b.setdefault("verified", "Verified")
