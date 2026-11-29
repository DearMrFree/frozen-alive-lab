---
title: The sugar flood
slug: ch04-glucose
kind: chapter
number: 4
kicker: Part II · The chemistry
summary: Within hours of the first ice crystal the liver empties itself of sugar into the blood. The timing is the whole trick, and it is the one part of the system this book can model quantitatively.
---

## A race against your own circulation

Here is the problem the frog faces at the moment ice begins.

It needs cryoprotectant in every cell of every organ. The cryoprotectant is glucose, stored as
glycogen in the liver. The delivery system is the bloodstream. And the bloodstream is about to
freeze.

This is the tightest constraint in the animal's whole winter. Ice takes fifteen to twenty hours
to reach its maximum [#C07], but circulation degrades long before that, as ice forms in the
vessels and as blood thickens with the very sugar being pumped. Everything that is going to
reach the heart, the kidney and the muscle has to leave the liver in the first hours.

{{figure: ice_perfusion}}

## What actually happens

Within minutes of nucleation, liver glycogen phosphorylase is activated, glycogen is broken
down, and glucose pours into the hepatic circulation and outward.

{{claim-box: C12}}

The numbers are extraordinary. Blood glucose reaches 257 µmol per millilitre in one study
[@P59] and 185 in another [@P60]. For scale, a human in diabetic crisis might reach 30 mM. The
frog is at eight times that and this is the healthy state.

Tissues do not share equally. In the 1986 measurements the distribution at peak was liver 188,
heart 140, kidney 74 and leg muscle 28 µmol per gram [@P59]. The 1985 study found a similar
ordering with different magnitudes: liver 388, heart 198, kidney 121, muscle 27 [@P60].

The ordering is the point. Liver, which makes it, keeps the most. Heart, which must restart
first, gets the next most. Muscle, which can wait until spring, gets about a seventh of what
the heart gets. This is not diffusion; it is a delivery schedule, enforced by proximity to the
liver and by how long each tissue's blood supply keeps working.

{{claim-box: C13}}

The kinetics confirm it. Liver glucose output runs at about 20 µmol per gram per hour over the
first seven hours, with a half-time near five hours [@P59]. By the time ice has finished
forming, the sugar has already gone where it is going.

## Modelling it

This is the one part of the system where enough measurements exist to build something testable:
a compartment model with liver, blood, heart, kidney and a lumped peripheral compartment,
exchange rates that fall as ice reduces perfusion, and glycogenolysis triggered by freezing.

{{figure: glucose_time}}

:::method
The model has five compartments and seven fitted rate constants. It was fitted only to the
1986 peak concentrations and the five-hour liver half-time &mdash; six numbers. Compartment
masses, tissue water contents and the baseline before freezing are assumptions, documented in
[chapter 14](ch14-virtual-lab.html). The fitting script is `scripts/calibrate_frog.py`; the
parameters it produced are in `data/model_calibration.json`, and the tests in
`tests/test_models.py` fail the build if the fit stops reproducing those six numbers.
:::

Two things that were *not* fitted come out of it anyway, and they are the reason to take the
model semi-seriously:

- **Glycogen consumption.** The model burns a little over 700 µmol per gram of liver in one
  freeze. The measured figure is "more than 700" [@P60]. Nothing in the fitting targeted this;
  it falls out of the rate constants and the duration.
- **Circulation arrest.** The fitted value for the ice fraction at which exchange stops lands
  near two-thirds &mdash; close to the measured maximum ice fraction [#C06]. The model is
  effectively saying: delivery continues until there is essentially no liquid left to deliver
  through.

And one thing fails, which [chapter 3](ch03-autumn.html) describes in detail: the model gets
repeated freeze-thaw cycling wrong for liver and heart.

{{lab: frog}}

## What the numbers cannot tell us

Three widely repeated statements about this surge could not be sourced.

{{claim-box: C14}}

The 40-to-60-fold rise, the five-minute onset, the propranolol block, the doubling heart rate:
all four appear in the materials this book grew from, and all four are repeated in secondary
accounts. None was traced to a primary measurement during corpus building. They may all be
correct. Until someone opens the papers, this book quotes absolute concentrations, which are
solid, and leaves the fold-changes alone.

The heart-rate claim deserves a sentence of its own, because it is the most interesting. If the
heart really does accelerate at nucleation, that is a deliberate pump-harder-while-you-still-can
response, and it would be one of the more elegant findings in the field. What is actually
documented is that the heart keeps beating into the early part of freezing and is the first
function to return on thaw [@P08]. The acceleration is folklore until shown otherwise.

:::gap
A chart recorder, a thermocouple and a frog would settle this in an afternoon. It is the
cheapest open question in the book, which is a good argument for why the obvious things do not
always get done.
:::

## The transporter question

Glucose does not cross membranes unaided; it needs transporters. Wood frog liver membranes are
reported to carry more glucose transporter sites than a freeze-intolerant frog's [#C22], which
is exactly what you would expect of an animal that has to
move a season's worth of sugar in a few hours.

That figure comes to this book through a bibliography rather than from the paper itself
[@P06], so it is graded unverified, and correction E32 flags the '4.7-fold' figure earlier
materials attach to it. But the qualitative claim &mdash; that the export machinery is amplified, not
just the substrate &mdash; matters for anyone thinking about translation. Loading a mammalian
cell with a frog's cryoprotectant concentration is not only a question of what you perfuse. It
is a question of what the membrane will let through, and how fast.

:::key
The frog's trick is not the sugar. Any cryobiologist can add sugar. The trick is making a whole
animal's worth of sugar appear, in the right places, in the few hours before the plumbing
stops.
:::
