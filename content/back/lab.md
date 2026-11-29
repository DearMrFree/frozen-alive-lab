---
title: The virtual laboratory
slug: lab
kind: back
kicker: Back matter
summary: Every instrument in one place. What each one computes, what it was calibrated against, and what it cannot tell you.
---

Six instruments. All of them run the equations described in
[chapter 14](ch14-virtual-lab.html), with parameters from
[the corpus](corpus.html#inputs). Each has a **Download CSV** button that exports exactly the
series on screen.

None of them predicts survival. They compute physical and chemical state &mdash; volumes,
concentrations, ice fractions, melting points &mdash; and leave the biology to the reader.

## Cell and tissue water transport

The core instrument. Watch a cell lose water as ice forms around it, and see the trade-off
that governs all of cryobiology: cool slowly and the cell dehydrates safely but extremely;
cool quickly and it keeps water that can only freeze where it must not.

**Try this.** Set the preparation to wood frog liver and the rate to 2 °C/min: the cell tracks
equilibrium and dehydration completes. Move to 5 °C/min and it falls behind &mdash; which is
precisely the threshold Barratt and colleagues measured [@P63]. Then switch to the human
hepatocyte and find the rate where the same thing happens to it. The difference between those
two rates is the translational problem in one number.

{{lab: cell}}

## Whole-frog freezing and glucose

Five compartments, ice formation, failing circulation and a liver emptying its glycogen
against the clock.

**Try this.** Leave everything at default and note the peaks at 24 hours against the measured
points. Then raise plasma urea from 10 to 180 mM, the difference between a temperate frog and
a dry-conditioned Alaska one, and watch the ice curve rather than the glucose. Then set the
cycle count to three and compare the peaks with zero cycles &mdash; that is the comparison the
model gets half wrong, described in [chapter 3](ch03-autumn.html).

{{lab: frog}}

## Freezing point and ice fraction

The arithmetic underneath everything else. How much of a solution is ice at a given
temperature, and how concentrated the unfrozen remainder becomes.

**Try this.** Set the solute to 0.25 osmol/kg, roughly plasma, and read the ice fraction at
&minus;5 °C. Then find the concentration that keeps ice below 65 per cent at &minus;16 °C,
the Alaska laboratory limit, and compare it with what the frog actually carries [#C17]. Watch
the residual-concentration readout as you go: the warning it gives above 1 osmol/kg is the
instrument telling you it has left the range where it is trustworthy.

{{lab: colligative}}

## Cryoprotectant mixtures

Build a solution from the agents the field actually uses and see what it does
thermodynamically.

**Try this.** Start with the frog's own pair &mdash; 0.25 M glucose, 0.09 M urea &mdash; and
note the melting point. Then reproduce a published supercooling cocktail with 3-OMG and PEG
and compare. The panel will not tell you which is less toxic, and toxicity is the limiting
factor in the field's best result [@P44]; that limitation is the most useful thing this
instrument has to teach.

{{lab: cocktail}}

## Preservation records

What has been preserved, for how long, and &mdash; the column that matters &mdash; how it was
judged. Filled bars were demonstrated by transplantation. Open bars were judged by perfusion,
a simulated transplant or a viability assay.

{{lab: benchmark}}

## Live database console

Queries ten public scientific APIs straight from your browser. Nothing is proxied through this
site and nothing is stored.

**Try this.** Search Europe PMC for `"Rana sylvatica" AND freeze` &mdash; the same query the
[research radar](updates.html) runs every day. Then try NCBI Nucleotide for
`txid45438[Organism] AND fr10` and see how little is there, which is the gap
[chapter 16](ch16-field.html) describes.

:::note
Some of these APIs do not send permissive cross-origin headers, and a browser cannot override
that. When a request fails, the console prints the exact URL and the `curl` command that will
work from a terminal, plus how to start the repository's own proxying server. The failure is
the browser's security model doing its job, not a broken query.
:::

{{lab: api}}

## Running the lab locally

```bash
git clone <this repository>
cd frozen-alive
pip install -r requirements.txt
python -m pytest tests            # parity and validation
python scripts/build.py           # rebuild the book
python -m http.server -d site 8000
```

For the API console without cross-origin limits, start the included server, which proxies the
same endpoints and adds a small REST interface to the models:

```bash
pip install fastapi uvicorn
python -m uvicorn server.app:app --reload
```

Then `POST /api/sim/cell` or `/api/sim/frog` with the same parameters the sliders set, and get
the same arrays back. The browser, the server, the figures and the test suite all call the
same code.
