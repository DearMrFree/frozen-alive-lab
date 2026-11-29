---
title: How the virtual laboratory works
slug: ch14-virtual-lab
kind: chapter
number: 14
kicker: Part V · The laboratory
summary: The equations, the measured constants, the fitted ones, the assumed ones, and an explicit account of what each instrument cannot do.
---

## Why a textbook contains a simulator

Because the alternative is a picture of a graph.

A reader who can change a parameter and watch the consequence learns something a static figure
cannot teach: which variables matter, how much, and where the model stops behaving sensibly. A
reader who can download the data behind the curve can check it. And a research programme that
has a working model of its own system can tell, before buying an incubator, which measurements
would actually change its mind.

The condition is that the model has to be honest about its own construction. This chapter is
that account.

## The cell and tissue model

### What it computes

Water leaving a cell during freezing, following Mazur's formulation [@P66] written in time
rather than temperature so that holds and arbitrary protocols work:

$$\frac{dV_w}{dt} = -L_p(T)\,A\,\frac{RT}{\bar v_w}\left[\ln a_{in} - \ln a_{out}\right]$$

with permeability following Arrhenius,

$$L_p(T) = L_{pg}\exp\left[-\frac{E_{Lp}}{R}\left(\frac{1}{T}-\frac{1}{T_{ref}}\right)\right]$$

and the external water activity set by the ice liquidus once extracellular ice exists,

$$\ln a_{out} = \frac{\Delta H_{fus}}{R}\left(\frac{1}{T_0}-\frac{1}{T}\right)$$

Inside the cell, activity follows an ideal solution of the non-permeating solutes plus whatever
cryoprotectant is present. An optional second equation lets cryoprotectant cross the membrane
during freezing, in the Kedem-Katchalsky manner without solvent drag.

For tissue rather than isolated cells, the geometry is a Krogh cylinder [@P67]: cells arranged
around a vessel in which the ice forms, with surface-to-volume ratio
$A/V = 2r_v/(r_k^2 - r_v^2)$.

### Where every number comes from

| Parameter | Value | Status | Source |
|---|---|---|---|
| Hydraulic conductivity $L_{pg}$, frog liver | 1.76 µm/min/atm | **Measured** | V01, [@P63] |
| Activation energy $E_{Lp}$, frog liver | 75.5 kcal/mol | **Measured** | V02, [@P63] |
| Osmotically inactive volume | 0.40 | **Measured** | V03, [@P63] |
| Sinusoid radius, Krogh radius | 18.4 µm, 32 µm | **Measured** | V05, [@P63] |
| Human hepatocyte $L_p$, $E_{Lp}$ | 1.6×10⁻¹³ m/(Pa·s), 2.4×10⁵ J/mol | **Measured** | V25 |
| Intracellular osmolality | 0.24 osmol/kg | *Assumed* | amphibian plasma, typical |
| Nucleation temperature | melting point − 1 K | *Assumed* | protocol choice |
| Solute permeability $P_s$ | 0 by default | **Gap V29** | never measured in this species |

Three measured values, three assumptions, one gap, in one small model. That ratio is typical
and is the reason the table exists.

### The validation it passes

Barratt and colleagues reported that dehydration of frog liver is complete at 2 °C/min and
incomplete at 5 °C/min [@P63] [#C10]. The model, given only their fitted parameters, reproduces
that threshold: about 98 per cent of possible dehydration at 2 °C/min and about 89 per cent at
5 °C/min, with peak intracellular supercooling more than tripling between the two.

That is a real test, because nothing in the model was tuned to produce it. It falls out of the
measured permeability and activation energy.

{{figure: lp_arrhenius}}

{{lab: cell}}

## The whole-frog model

### Structure

Five compartments &mdash; liver, blood, heart, kidney, and a lumped periphery &mdash; with:

- ice approaching a colligative equilibrium at a fitted rate;
- circulation falling linearly with ice fraction and stopping at a fitted threshold;
- glycogenolysis triggered by freezing, with a signal that decays after nucleation;
- glucose exchange between compartments, scaled by perfusion.

### What was fitted, and to what

Seven constants, fitted to **six numbers**: the five peak glucose concentrations at 24 hours
and the five-hour liver half-time, all from 1986 [@P59] [#C12] [#C13]. The script is
`scripts/calibrate_frog.py` and the output is `data/model_calibration.json`, both in the
repository.

Everything else &mdash; compartment masses as fractions of body mass, tissue water contents,
baseline glucose, clearance rate after thawing &mdash; is assumed. Those assumptions are listed
in the model source with that word attached.

### What it gets right without being told

Two emergent results, neither targeted by the fitting:

- **Glycogen consumption** comes out a little above 700 µmol/g, against a measured "more than
  700" [@P60].
- **The circulation-arrest threshold** fits to around two-thirds, close to the independently
  measured maximum ice fraction [#C06].

### What it gets wrong

{{figure: freeze_thaw}}

Repeated freeze-thaw cycling. The model predicts more glucose in peripheral tissue and less in
liver and heart; the measurements report more in all three, with the largest gains in muscle
and heart [@P25] [#C18]. [Chapter 3](ch03-autumn.html) sets out the three candidate
explanations and the measurement that would separate them.

:::note
This failure is kept visible in the book and in the test suite rather than tuned away. Fitting
the cycling result by adding a parameter would make the model agree with the data without
making it right, and the disagreement is currently the most informative thing the model
produces.
:::

{{lab: frog}}

## The colligative calculator

The simplest instrument and the one with the clearest limits. Melting point $T_m = -K_f \cdot
\text{osm}$, equilibrium ice fraction, residual concentration in the unfrozen fraction, latent
heat. Ideal-solution relations throughout.

Above roughly 1 osmol/kg these drift from reality, and real solutions deviate increasingly as
freeze concentration proceeds. The panel says so when you cross that line, which is a small
thing that matters: a tool that reports its own invalidity is more useful than a more accurate
one that does not.

{{lab: colligative}}

## Parity, and why it exists

Every model is written twice: Python in `labcore/`, JavaScript in
`site_src/assets/js/lab/models.js`. The test `tests/test_parity.py` runs both over a set of
cases and fails if any output differs by more than one part in a million.

:::method
Two implementations could both be wrong in the same way, and parity would not catch it. What
parity does catch is the much more common failure: a browser widget that has quietly drifted
from the published figures because somebody fixed a bug in one language and not the other. In
a living book that is updated by an agent, that drift is the realistic risk.
:::

A second test, `tests/test_models.py`, asserts that the models still reproduce the measurements
they were calibrated against. If a future edit breaks the glucose fit or the cooling-rate
threshold, the build fails rather than publishing a book whose figures no longer match its
sources.

## What none of these instruments can do

Stated flatly, because the temptation runs the other way:

- **They cannot predict survival.** There is no viability output anywhere in this lab. Survival
  depends on membrane chemistry, protein stability, ischaemia and reperfusion &mdash; none of
  it in these equations. An earlier version of this project displayed a viability percentage
  computed from hand-set constants; it was removed, and [correction E14](corpus.html#corrections)
  records why.
- **They cannot model organs other than liver.** Gap V30. Any kidney or heart curve would be
  liver's curve relabelled.
- **They cannot model cryoprotectant movement during freezing** without a permeability that
  does not exist for this species. Gap V29.
- **They do not know about proteins.** Fr10's recrystallisation inhibition [#C32] is nowhere in
  these equations, because recrystallisation is not modelled at all.
- **They are ideal-solution models.** At the concentrations the frog actually reaches, that is
  an approximation and sometimes a poor one.

:::key
A simulator in a textbook earns its place by being falsifiable. These instruments make
quantitative predictions that an experiment could contradict, and the list above says exactly
where to point the experiment. A model that could not be wrong would not be worth running.
:::

## Running it yourself

```bash
git clone <this repository>
cd frozen-alive
pip install -r requirements.txt

python -m pytest tests          # parity and validation
python scripts/calibrate_frog.py  # refit the whole-frog model
python scripts/build.py           # rebuild the book
python -m http.server -d site     # read it locally
```

Each instrument on these pages has a **Download CSV** button that exports exactly the series
being plotted, so a figure in this book can be reproduced, checked or replotted without going
through the browser at all.
