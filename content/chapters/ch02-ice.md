---
title: The architecture of ice
slug: ch02-ice
kind: chapter
number: 2
kicker: Part I · The animal
summary: Why freezing kills, why it does not kill this animal, and the single physical trade-off — cooling rate against cell water — that the whole field turns on.
---

## Why freezing kills

A cell is a bag of water with machinery in it. Freeze the bag and two things go wrong, and they
are opposites, which is what makes the problem hard.

**If ice forms inside the cell**, it is mechanically lethal. Growing crystals shear membranes
and organelles. There is no known way for a cell with substantial internal ice to recover
[#C08]. Intracellular ice formation is the thing every cryobiological protocol is designed to
avoid.

**If ice forms outside the cell**, it concentrates everything left behind. Pure ice excludes
solutes, so as extracellular water crystallises, the remaining liquid gets saltier and more
concentrated. Water then leaves the cell by osmosis, and the cell shrinks. Shrink it far
enough and membranes fail, proteins denature at ionic strengths they never evolved to meet, and
the cell dies of something closer to desiccation than to cold.

So the cell is caught between a mechanical death and an osmotic one. This is the classic
"two-factor hypothesis" of freezing injury, and the single variable that decides which one gets
you is **how fast you cool**.

{{figure: cooling_rate}}

## The trade-off, in one figure

The curves above come from the measured properties of wood frog liver [@P63], run through the
water-transport model described in [chapter 14](ch14-virtual-lab.html). The dashed line is the
equilibrium volume: where a cell would sit if it had unlimited time to lose water at each
temperature.

Cool slowly &mdash; half a degree or two degrees per minute &mdash; and the cell tracks the
dashed line. Water has time to leave; the cell dehydrates in step with the advancing ice; the
inside never becomes supercooled enough to nucleate on its own. The cost is that the cell ends
up very small and very concentrated.

Cool quickly &mdash; ten or twenty degrees per minute &mdash; and the cell cannot keep up.
Water that should have left is still inside when the temperature drops below the point where
the cell's own contents would freeze. Now the interior is supercooled, and supercooled water in
a cell with membranes and particles in it does not stay liquid for long.

{{claim-box: C10}}

The wood frog never experiences anything like ten degrees per minute. Soil cools slowly; the
animal's own latent heat slows it further. Field body temperatures fall at fractions of a
degree per hour. The frog is living permanently in the left-hand regime, and the whole of its
biochemistry is an optimisation of the osmotic branch of the trade-off &mdash; making extreme
dehydration survivable &mdash; rather than a defence against intracellular ice.

:::note
This is the first point where the animal and the engineer part company. A cryobiologist
preserving a human organ can choose the cooling rate. The frog cannot, and does not need to:
its rate is fixed slow by physics. What the frog has optimised is everything that happens
*after* the water leaves. That is what might transfer.
:::

{{lab: cell}}

## Starting the ice on purpose

Here the animal does something counter-intuitive. It does not try to avoid freezing as long as
possible. It triggers it early, deliberately, at a high subzero temperature.

The logic is in the physics of supercooling. A solution cooled below its melting point does not
freeze immediately; it needs a nucleation site. Without one, body fluids can supercool several
degrees. That sounds useful &mdash; and for some insects it is &mdash; but for an animal that
will eventually freeze anyway, it is dangerous. The deeper the supercooling when nucleation
finally happens, the faster the ice front propagates, because the thermodynamic driving force is
larger. Fast ice is exactly the kind that reaches the inside of cells.

So the frog nucleates early. Two routes are known or strongly suspected:

- **Inoculative freezing through the skin.** Amphibian skin is permeable, and the animal
  overwinters in damp litter. Contact with external ice below the freezing point of body fluids
  (around &minus;0.5 °C) seeds the body directly.
- **Ice-nucleating activity in the blood.** Wood frog plasma carries nucleating activity
  [@P05] [#C09], which would ensure that if external seeding does not happen, internal
  nucleation still occurs early and in the extracellular compartment.

Both routes do the same job: start the ice outside the cells, at the warmest possible
temperature, so that it grows slowly.

:::key
Nucleation is a control point, not an accident. An animal that chooses when and where ice
starts has converted an uncontrolled catastrophe into a managed process. This idea &mdash;
controlled extracellular nucleation &mdash; has already crossed into the preservation
literature, where bacterial ice nucleators are used to seed partial-freezing protocols at the
desired temperature instead of waiting for random nucleation.
:::

## How much ice, and how fast

Once nucleation happens, ice spreads through the extracellular compartments: the abdominal
cavity, the lymph sacs, the spaces between muscle fibres. Water is drawn out of cells to feed
it. The animal becomes rigid. The eyes go white as the lenses partially freeze.

{{claim-box: C06}}

Sixty-five to seventy per cent of total body water becomes ice [@P38]. This is a remarkable
number in both directions. It is enormous &mdash; two-thirds of the animal's water is solid.
It is also bounded: the remaining third stays liquid, and it is in that third that the cells
sit, shrunken, concentrated, and alive.

The limit is not biological, it is colligative. Dissolved solutes depress the freezing point,
so at any given temperature there is an equilibrium fraction of water that can be ice and a
fraction that cannot. As ice forms, the remaining solution concentrates, which depresses its
freezing point further, which stops more ice forming. The system finds a balance.

{{figure: ice_fraction}}

That self-limiting behaviour is the quiet hero of the whole system, and it is what the
cryoprotectants in [chapters 4](ch04-glucose.html) and [5](ch05-urea.html) exploit. The frog
cannot stop ice. It can decide how much forms at a given temperature, by deciding how much
sugar and urea it carries.

{{lab: colligative}}

Timing is slower than intuition suggests.

{{claim-box: C07}}

Fifteen to twenty hours to reach maximum ice [@P38]. Not minutes. A full day, during which the
animal is progressively freezing from the outside in, and during which &mdash; as
[chapter 4](ch04-glucose.html) describes &mdash; it is frantically moving sugar while it still
can.

:::caution
Earlier materials behind this book gave much more precise kinetics: maximum ice at about 24
hours, a half-time of 6.5 hours, a linear rate near 2 per cent per hour, attributed to a 1994
magnetic-resonance study [@P07]. Those numbers were not confirmed against that paper during
corpus building, and the review that was checked gives the looser 15-to-20-hour figure. The
precise version is listed as correction E15 and should not be printed until someone opens the
1994 paper. Precision that cannot be traced is worse than vagueness that can.
:::

## What stops

By the time ice formation is complete, the animal has no heartbeat, no breathing and no
circulation [#C11]. These are not degraded functions. They are absent. Reviews add that there
is no detectable brain activity; nobody has published the recording that would show it, and
that measurement is itself one of the gaps this book lists.

This is the fact that makes the wood frog interesting to medicine and the fact that makes it
philosophically awkward. By every clinical criterion available at a bedside, a frozen wood frog
is dead. It is not in a coma, not in shallow torpor, not slowed. It is stopped. The information
needed to restart it is held entirely in structure &mdash; in the arrangement of molecules in
cells that are not doing anything.

And then, months later, the structure starts itself again.

:::voice
"To be human is to be an explorer."
:::

[Chapter 9](ch09-thaw.html) is about the restart, and it is the shortest chapter in this book,
because it is the part nobody has worked out.
