"""Generate the book's figures as SVG, from the data files and the models.

Every figure is reproducible: no hand-drawn values, no decorative data. Colours come from a
palette that works on both light and dark page backgrounds.
"""
from __future__ import annotations

import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MultipleLocator  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from labcore import cell, frog, colligative, benchmarks  # noqa: E402

INK = "#1b1b1f"
MUTED = "#6b6b76"
GRID = "#d8d8e0"
SERIES = ["#2d6cdf", "#c6522a", "#1f8a70", "#8a5cd0", "#b0870f", "#4a4a55"]

plt.rcParams.update({
    "figure.dpi": 110, "savefig.bbox": "tight", "savefig.pad_inches": 0.08,
    "font.family": "DejaVu Sans", "font.size": 9.5,
    "axes.edgecolor": MUTED, "axes.labelcolor": INK, "axes.titlesize": 10.5,
    "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlepad": 9,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "legend.fontsize": 8.5,
    "figure.facecolor": "none", "axes.facecolor": "none", "savefig.facecolor": "none",
})

FIGS = {}


def fig(name, title, caption, alt):
    def deco(fn):
        FIGS[name] = {"fn": fn, "title": title, "caption": caption, "alt": alt}
        return fn
    return deco


# --------------------------------------------------------------------------- figures
@fig("cooling_rate", "Cooling rate decides where the ice forms.",
     "Liver cell volume against temperature at four cooling rates, from the measured wood frog liver "
     "parameters (V01–V03). The dashed line is the equilibrium volume: a cell sitting on it has lost all "
     "the water thermodynamics asks it to lose. At 0.5 and 2 °C/min the cells track equilibrium. At 10 and "
     "20 °C/min they fall behind and stay swollen, holding water that can only freeze where it must not.",
     "Four curves of relative cell volume against temperature; slow cooling follows the equilibrium line, fast cooling stays above it.")
def f_cooling_rate(ax):
    p = cell.CellParams.preset("frog_liver")
    for i, b in enumerate([0.5, 2, 10, 20]):
        r = cell.simulate(p, cell.Protocol(segments=[{"rate": b, "to": -20}]), record_every=0.02)
        ax.plot(r["T"], r["v_rel"], color=SERIES[i], lw=1.7, label=f"{b} °C/min")
    r = cell.simulate(p, cell.Protocol(segments=[{"rate": 0.1, "to": -20}]), record_every=0.2)
    ax.plot(r["T"], r["v_eq_rel"], color=INK, lw=1.0, ls="--", label="equilibrium")
    ax.set_xlim(0, -20)
    ax.set_ylim(0.35, 1.02)
    ax.set_xlabel("Temperature (°C)")
    ax.set_ylabel("Cell volume (fraction of isotonic)")
    ax.legend(loc="upper right", ncol=2)


@fig("glucose_time", "Glucose floods the organs in the first hours of freezing.",
     "The whole-frog model, calibrated to the 1986 measurements (V09, V10) shown as points at 24 hours. "
     "Liver empties its glycogen first; blood carries the sugar outward; muscle and other peripheral tissue "
     "receive the least, and receive it last, because circulation is already failing as ice spreads.",
     "Five rising curves of glucose concentration over 48 hours, with measured values marked at 24 hours.")
def f_glucose_time(ax):
    p = frog.FrogParams.calibrated()
    r = frog.simulate(p, frog.FrogProtocol([{"temp": -2.5, "hours": 48}]), record_every=0.25)
    targets = {"blood": 257, "liver": 188, "heart": 140, "kidney": 74, "periphery": 28}
    labels = {"blood": "Blood", "liver": "Liver", "heart": "Heart", "kidney": "Kidney", "periphery": "Periphery"}
    for i, k in enumerate(["blood", "liver", "heart", "kidney", "periphery"]):
        ax.plot(r["t"], r[k], color=SERIES[i], lw=1.7, label=labels[k])
        ax.plot([24], [targets[k]], marker="o", ms=5, color=SERIES[i], mec="white", mew=1.2, zorder=5)
    ax.set_xlabel("Hours frozen")
    ax.set_ylabel("Glucose (µmol/mL or µmol/g)")
    ax.set_xlim(0, 48)
    ax.xaxis.set_major_locator(MultipleLocator(12))
    ax.legend(loc="lower right", ncol=2)


@fig("ice_perfusion", "Ice forms over a day, and circulation stops long before it finishes.",
     "Ice fraction and relative circulation from the same model run. The frog has only the first hours, "
     "while blood still moves, to distribute everything its cells will need for the next seven months.",
     "An ice curve rising over about 15 hours while a perfusion curve falls to zero within the first hours.")
def f_ice_perfusion(ax):
    p = frog.FrogParams.calibrated()
    r = frog.simulate(p, frog.FrogProtocol([{"temp": -2.5, "hours": 36}]), record_every=0.1)
    ax.plot(r["t"], [i * 100 for i in r["ice"]], color=SERIES[0], lw=1.9, label="Ice (% of body water)")
    ax.plot(r["t"], [x * 100 for x in r["perf"]], color=SERIES[1], lw=1.9, label="Circulation (% of normal)")
    ax.set_xlabel("Hours after nucleation")
    ax.set_ylabel("Per cent")
    ax.set_xlim(0, 36)
    ax.set_ylim(0, 102)
    ax.legend(loc="center right")


@fig("ice_fraction", "How cold, and how much antifreeze, decide how much of you turns to ice.",
     "Equilibrium ice fraction against temperature for four plasma compositions from the corpus. Each "
     "curve starts at its own melting point. Adding solute shifts the whole curve right and down: the frog's "
     "glucose and urea do not prevent freezing, they decide how much ice forms at a given temperature.",
     "Four curves of ice fraction against temperature, each shifted right by its solute concentration.")
def f_ice_fraction(ax):
    import numpy as np
    scen = colligative.plasma_scenarios()
    pick = [(scen[0], "Temperate frog, unfrozen"),
            (scen[1], "Alaska winter, hydrated"),
            (scen[3], "Frozen blood, peak glucose"),
            (scen[4], "Liver fluid, 2.1 M cryoprotectant")]
    for i, (sc, label) in enumerate(pick):
        t = np.linspace(-0.02, -20, 800)
        y = [colligative.ice_fraction(sc["osm"], tc) * 100 for tc in t]
        ax.plot(t, y, color=SERIES[i], lw=1.7, label=f'{label} ({sc["osm"]:.2f})')
    ax.axhspan(65, 70, color=SERIES[2], alpha=0.10)
    ax.annotate("measured in frozen frogs: 65\u201370 %", xy=(-13.6, 61), fontsize=8, color=MUTED)
    ax.set_xlim(0, -20)
    ax.set_ylim(0, 100)
    ax.set_xlabel("Temperature (\u00b0C)")
    ax.set_ylabel("Water frozen (%)")
    ax.legend(loc="lower right", title="Plasma composition (osmol/kg)", fontsize=8, title_fontsize=8)


@fig("benchmarks", "What has actually been kept, and for how long.",
     "Published preservation durations on a logarithmic scale, with the wild wood frog for comparison. "
     "Filled bars were demonstrated by transplantation; open bars were judged by perfusion, simulated "
     "transplant or viability assay. The distinction matters more than the duration.",
     "Horizontal log-scale bar chart of preservation durations from 6 hours to 4632 hours.")
def f_benchmarks(ax):
    rows = sorted(benchmarks.BENCHMARKS, key=lambda b: b["hours"])
    transplanted = {"frog", "berendsen", "que", "filz", "han"}
    y = range(len(rows))
    for i, b in zip(y, rows):
        filled = b["id"] in transplanted
        ax.barh(i, b["hours"], color=SERIES[0] if filled else "none",
                edgecolor=SERIES[0], lw=1.3, height=0.62)
        lbl = f'{b["hours"]/24:.0f} d' if b["hours"] >= 48 else f'{b["hours"]:.0f} h'
        ax.text(b["hours"] * 1.12, i, lbl, va="center", fontsize=8, color=MUTED)
    ax.set_yticks(list(y))
    ax.set_yticklabels([b["label"] for b in rows], fontsize=8.2)
    ax.set_xscale("log")
    ax.set_xlim(3, 20000)
    ax.set_xlabel("Hours preserved (log scale)")
    ax.grid(axis="y", visible=False)


@fig("evidence_grades", "How much of this book is actually settled.",
     "Every graded claim in the evidence ledger, by domain and grade. Translation and thaw hold most of "
     "the open and unverified claims; the animal's own biochemistry is where the field is firmest. A reader "
     "can see at a glance which chapters stand on measurements and which stand on one paper.",
     "Stacked horizontal bars per domain showing counts of established, supported, contested, unverified and open claims.")
def f_evidence(ax):
    claims = json.load(open(os.path.join(ROOT, "data", "claims.json")))["items"]
    order = ["established", "supported", "contested", "unverified", "open"]
    colors = {"established": "#1f8a70", "supported": "#2d6cdf", "contested": "#b0870f",
              "unverified": "#c6522a", "open": "#8a5cd0"}
    domains = []
    for c in claims:
        if c["domain"] not in domains:
            domains.append(c["domain"])
    domains = domains[::-1]
    for gi, g in enumerate(order):
        left = []
        vals = []
        for d in domains:
            n = sum(1 for c in claims if c["domain"] == d and c["grade"] == g)
            prior = sum(1 for c in claims if c["domain"] == d and c["grade"] in order[:gi])
            vals.append(n)
            left.append(prior)
        ax.barh(range(len(domains)), vals, left=left, color=colors[g], height=0.62,
                label=g.title() if g != "open" else "Open question")
    ax.set_yticks(range(len(domains)))
    ax.set_yticklabels(domains, fontsize=8.4)
    ax.set_xlabel("Number of claims")
    ax.set_xlim(0, 13.5)
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right", ncol=2, fontsize=7.8)


@fig("freeze_thaw", "Repeated freezing makes more antifreeze — and the model only half agrees.",
     "Model glucose after three freeze–thaw cycles plus a final freeze, divided by one continuous freeze of "
     "the same total frozen time. Values above one mean cycling helped. The field measurement (V09, P25) "
     "found the largest gains in muscle and heart; the model reproduces the direction for peripheral tissue "
     "and gets liver and heart wrong. This is the clearest open failure of the current model.",
     "Bar chart of model ratios by compartment against reported field ratios, showing agreement only for peripheral tissue.")
def f_freeze_thaw(ax):
    p = frog.FrogParams.calibrated()
    cyc = frog.simulate(p, frog.FrogProtocol.freeze_thaw_cycles(3, -2.5, 3.0, 12, 12, 24), record_every=1)
    lin = frog.simulate(p, frog.FrogProtocol([{"temp": -2.5, "hours": 60}]), record_every=1)
    comp = ["periphery", "heart", "liver"]
    reported = {"periphery": 5.7, "heart": 5.4, "liver": 2.7}
    xs = range(len(comp))
    model = [cyc[c][-1] / max(lin[c][-1], 1e-9) for c in comp]
    ax.bar([x - 0.19 for x in xs], model, width=0.36, color=SERIES[0], label="This model")
    ax.bar([x + 0.19 for x in xs], [reported[c] for c in comp], width=0.36,
           color="none", edgecolor=SERIES[1], lw=1.4, label="Reported (P25)")
    ax.axhline(1.0, color=MUTED, lw=0.9, ls=":")
    ax.set_xticks(list(xs))
    ax.set_xticklabels(["Peripheral\n(leg muscle)", "Heart", "Liver"])
    ax.set_ylabel("Glucose, cycled ÷ continuous")
    ax.legend(loc="upper right")


@fig("lp_arrhenius", "Permeability collapses as the frog cools.",
     "Water permeability against temperature for wood frog liver and, for comparison, an isolated human "
     "hepatocyte, on the measured activation energies (V01, V02, V25). Both fall steeply, which is why a "
     "cell that has not finished losing water by about −5 °C will not finish at all.",
     "Two steeply falling curves of hydraulic conductivity against temperature on a log axis.")
def f_lp(ax):
    import numpy as np
    t = np.linspace(0, -20, 300)
    for i, name in enumerate(["frog_liver", "human_hepatocyte"]):
        p = cell.CellParams.preset(name)
        y = [cell.lp_at(p, tc + 273.15) for tc in t]
        label = "Wood frog liver (V01, V02)" if i == 0 else "Human hepatocyte (V25)"
        ax.plot(t, y, color=SERIES[i], lw=1.8, label=label)
    ax.set_yscale("log")
    ax.set_xlim(0, -20)
    ax.set_xlabel("Temperature (°C)")
    ax.set_ylabel("Hydraulic conductivity (µm/min/atm)")
    ax.legend(loc="lower left")


@fig("funding_timeline", "Where the federal money is, and where it is not.",
     "Active and recently ended US federal awards relevant to this work, by end date. Every one funds "
     "engineering: cryoprotectants, vitrification, perfusion, hibernation pharmacology. None funds the "
     "wood frog's own biochemistry.",
     "Horizontal timeline bars of federal award periods from 2017 to 2031, grouped by agency.")
def f_funding(ax):
    import datetime as dtm
    rows = json.load(open(os.path.join(ROOT, "data", "federal_projects.json")))["items"]

    def parse(s):
        s = (s or "").strip()[:10]
        try:
            return dtm.date.fromisoformat(s)
        except ValueError:
            return None

    def agency_of(r):
        a = r["agency"].replace("Recently ended:", "").strip()
        for key in ("NSF", "NIH", "ARPA-H", "DARPA"):
            if a.startswith(key):
                return key
        return a.split()[0]

    plot = []
    for r in rows:
        a = parse(r.get("start"))
        b = parse((r.get("end") or "").split()[0])
        if a and b and b > a:
            plot.append((a, b, r))
    plot.sort(key=lambda x: x[1])
    agency_color = {k: SERIES[i] for i, k in enumerate(("NSF", "NIH", "ARPA-H", "DARPA"))}
    for i, (a, b, r) in enumerate(plot):
        key = agency_of(r)
        agency_color.setdefault(key, SERIES[len(agency_color) % len(SERIES)])
        ended = r["agency"].startswith("Recently ended")
        ax.barh(i, (b - a).days / 365.25, left=a.year + a.timetuple().tm_yday / 365.25,
                color=agency_color[key], height=0.58, alpha=0.45 if ended else 1.0)
    ax.set_yticks(range(len(plot)))
    ax.set_yticklabels([r["award"][:12] + " \u00b7 " + r["pis"].split(",")[0][:22] for _, _, r in plot], fontsize=7.6)
    ax.axvline(2026 + 332 / 365.25, color=INK, lw=1.1, ls="--")
    ax.annotate("today", xy=(2027.02, -0.5), fontsize=8, color=INK)
    ax.set_xlabel("Year")
    ax.set_ylim(-1.2, len(plot) - 0.3)
    ax.grid(axis="y", visible=False)
    used = [k for k in agency_color if any(agency_of(r) == k for _, _, r in plot)]
    handles = [plt.Rectangle((0, 0), 1, 1, color=agency_color[k]) for k in used]
    handles.append(plt.Rectangle((0, 0), 1, 1, color=MUTED, alpha=0.45))
    ax.legend(handles, used + ["recently ended"], loc="lower right", ncol=4, fontsize=7.4)


@fig("cryoprotectant_space", "The frog works in a corner of the design space that medicine has mostly avoided.",
     "Preservation temperature against cryoprotectant concentration. Vitrification needs molar synthetic "
     "cryoprotectants and very low temperatures; clinical cold storage uses almost none and stays above "
     "freezing. The wood frog sits in between, with high-subzero temperatures and sugars its own cells make — "
     "the same corner the partial-freezing and supercooling groups are now working in.",
     "Scatter plot of preservation temperature against cryoprotectant concentration with labelled regions.")
def f_space(ax):
    pts = [
        ("Clinical cold storage", 0.05, 4, SERIES[5], (8, -2), "left"),
        ("Wood frog, liver fluid", 2.1, -16, SERIES[2], (9, 1), "left"),
        ("Wood frog, muscle fluid", 0.2, -16, SERIES[2], (-9, 1), "right"),
        ("Supercooling, rat liver", 0.3, -6, SERIES[0], (9, -3), "left"),
        ("Supercooling, human liver", 0.3, -4, SERIES[0], (9, 6), "left"),
        ("Partial freezing, rat liver", 0.5, -15, SERIES[1], (0, -15), "center"),
        ("Isochoric, pig liver", 0.02, -2, SERIES[3], (8, 2), "left"),
        ("Vitrification, rat kidney", 8.0, -150, SERIES[4], (-9, 0), "right"),
    ]
    for label, conc, temp, color, off, ha in pts:
        ax.scatter([max(conc, 0.02)], [temp], s=58, color=color, zorder=4, edgecolor="white", lw=1.1)
        ax.annotate(label, xy=(max(conc, 0.02), temp), xytext=off, textcoords="offset points",
                    fontsize=7.8, color=INK, ha=ha, va="center")
    ax.set_xscale("log")
    ax.set_yscale("symlog", linthresh=10)
    ax.set_xlim(0.012, 60)
    ax.set_ylim(12, -260)
    ax.axhline(0, color=MUTED, lw=0.9)
    ax.set_xlabel("Cryoprotectant concentration (mol/L, log)")
    ax.set_ylabel("Storage temperature (°C)")


def build(outdir: str) -> dict:
    os.makedirs(outdir, exist_ok=True)
    out = {}
    for name, spec in FIGS.items():
        w, h = (6.4, 4.0)
        if name in ("benchmarks", "evidence_grades", "funding_timeline"):
            w, h = 6.6, 4.4
        f, ax = plt.subplots(figsize=(w, h))
        spec["fn"](ax)
        f.savefig(os.path.join(outdir, f"{name}.svg"), format="svg", transparent=True)
        plt.close(f)
        out[name] = {k: spec[k] for k in ("title", "caption", "alt")}
    # favicon
    with open(os.path.join(outdir, "favicon.svg"), "w") as fh:
        fh.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
                 '<rect width="32" height="32" rx="7" fill="#12303f"/>'
                 '<path d="M9 21c0-5 3-9 7-9s7 4 7 9" fill="none" stroke="#7fd4c1" stroke-width="2.4" stroke-linecap="round"/>'
                 '<circle cx="12.5" cy="13.5" r="1.7" fill="#7fd4c1"/><circle cx="19.5" cy="13.5" r="1.7" fill="#7fd4c1"/>'
                 '<path d="M16 24v3M11 23l-2 2M21 23l2 2" stroke="#7fd4c1" stroke-width="1.8" stroke-linecap="round"/></svg>')
    return out


if __name__ == "__main__":
    d = build(os.path.join(ROOT, "site", "assets", "img"))
    print(f"{len(d)} figures:", ", ".join(d))
