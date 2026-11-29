---
title: Organ by organ
slug: ch08-organs
kind: chapter
number: 8
kicker: Part III · Organ by organ
summary: Freezing is not one problem. Each organ faces a different version of it, gets a different share of the protection, and — for anyone planning experiments — comes with a different set of missing numbers.
---

## A division of labour

A frozen frog is not uniformly frozen. Different organs lose different fractions of their
water, receive different cryoprotectant concentrations, and face different risks. The whole
animal survives because each part solves a different problem.

{{claim-box: C17}}

Muscle loses up to half its water; liver up to two-thirds. In the fluid that remains,
cryoprotectant reaches about 0.2 M in muscle and 2.1 M in liver [@P22] &mdash; a tenfold range
inside the same animal at the same moment.

Hold those two numbers together and something surprising emerges. Liver loses *more* water and
ends up with *more* cryoprotectant, which is the same statement twice: the water left is
concentrated by what it leaves behind. The tissue closest to the glucose source gets both the
most dehydrated and the most protected.

## The organs, one at a time

**Liver** is the factory. It holds the glycogen, makes the glucose, synthesises the urea, and
keeps the highest concentration of both. It is also the only organ in this corpus with measured
water-transport parameters [#C10] &mdash; which is an accident of the research history rather
than a statement about importance.

It is also, for the venture that produced this book, the organ to avoid. Liver regenerates
readily, so preservation damage is masked by recovery. If you want to know whether a protocol
preserved a tissue, do not test it on a tissue that repairs itself.

**Heart** is the most interesting, because it has the hardest job on both ends. It must keep
beating as long as possible while the sugar is distributed, then stop, then be the first thing
to restart. It receives the second-highest glucose concentration &mdash; 140 µmol/g in 1986,
198 in 1985 [@P59; @P60] &mdash; which is consistent with being prioritised.

It is also the organ with the most direct clinical parallel. A donor heart is usually described as the most
time-limited organ in transplantation [#C59] &mdash; a figure this book has still not traced to a
registry, while the liver's 8&ndash;10 hour limit has a source [#C42], which makes the comparison with an animal whose
heart stops for two hundred days the obvious place to point.

**Kidney** receives an intermediate share: 74 µmol/g in 1986, 121 in 1985. It is the organ
where the epigenetic work has concentrated [@P52; @P55], so more is known about its regulation
than about its mechanics.

For the research programme, kidney is the recommended first tissue. It does not regenerate
confusingly, it tests osmotic shrinkage and urea handling directly, and there is published
molecular work to replicate against.

**Brain** receives the least attention in the literature and raises the sharpest questions.
Histone modifications respond to freeze-thaw in brain tissue [@P51], which tells us the organ
is regulating rather than merely enduring. How neurons survive the osmotic excursion, and
whether synaptic structure is preserved or rebuilt, is not addressed anywhere in this corpus.

A frozen frog has no heartbeat for two hundred days [#C11] and then behaves normally. Whether its
brain is electrically silent throughout has never been recorded. Whatever that implies about where the animal's learned state resides, nobody in this
literature has asked it.

**Skeletal muscle** comes last in every sense: 27&ndash;28 µmol/g of glucose, a seventh of what
the heart gets, delivered last. Muscle can afford to wait, and the delivery schedule reflects
it. Motor coordination is correspondingly slow to return on thaw.

**Eye lenses** freeze partially and turn opaque white. They clear on thawing. This is a small
detail that makes an important point: the animal tolerates visible structural change in a
highly ordered tissue and recovers from it.

## Why the ordering matters for engineering

The frog's distribution is not egalitarian, and that is the lesson. It is triaged by how soon
each organ will be needed and how close it sits to the source.

An engineer preserving a single organ does not inherit that constraint &mdash; perfusion can
deliver cryoprotectant uniformly. But the frog's priority ordering is still a hypothesis worth
testing: it may encode which tissues are *intrinsically* most vulnerable. If muscle survives on
a seventh of the heart's protection, muscle may simply be harder to damage.

{{lab: cell}}

Switch the preparation between frog liver and human hepatocyte in the panel above. The frog's
parameters produce a cell that empties fast and completely at slow cooling rates. The human
cell, with a different activation energy, behaves differently &mdash; and that difference is
the translational problem in miniature.

## What is missing, organ by organ

This is the part of the chapter that should shape anyone's experimental plan.

{{claim-box: C10}}

One organ has measured transport parameters. The three organs the founding conversation
identified as targets &mdash; kidney, heart, brain &mdash; have none. There is no Lp, no
activation energy, no osmotically inactive volume, and no geometry for any of them in this
corpus.

:::gap
**V30 is the most consequential gap in the book.** Without organ-specific transport
parameters, the simulator cannot model the organs anyone actually wants to preserve. Any curve
it draws for kidney or heart is liver's curve wearing a different label. This is study ST02,
and it uses a published method on tissue the programme will already be collecting.
:::

A second gap sits underneath it.

:::gap
**V29: nobody has measured how fast glucose or urea cross any wood frog cell membrane.** The
transport model can be run in one-parameter mode, where cryoprotectant is loaded beforehand and
stays put. The two-parameter version, where solute moves during freezing, needs a permeability
that does not exist for this species. Study ST01, and the cheapest experiment in the
programme.
:::

## Cells, where the measurements are better

Below the organ level, one dataset in this corpus is unusually complete: wood frog red blood
cells.

Erythrocytes haemolyse in saline at or below &minus;4 °C. Add 1,500 mM glycerol and haemolysis
falls by 94 per cent; 1,500 mM glucose gives 84 per cent [@P64]. There are osmotic fragility
figures in both directions.

This is a dose-response, in a defined cell type, with a measured endpoint &mdash; the kind of
data a model can be tested against rather than fitted to. It is listed as a held-out validation
set in [the research programme](ch15-programme.html) for exactly that reason.

:::note
It is also a useful corrective to frog mystique. Wood frog red cells are not magically
freeze-proof. Put them in saline and freeze them and they burst like anyone else's. The
protection is in the chemistry the animal surrounds them with, not in some intrinsic toughness
of frog membranes. That is encouraging for translation: chemistry is portable.
:::
