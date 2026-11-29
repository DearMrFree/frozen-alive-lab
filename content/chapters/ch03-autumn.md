---
title: Preparing all autumn
slug: ch03-autumn
kind: chapter
number: 3
kicker: Part I · The animal
summary: Freeze tolerance is not a reflex. Most of it is loaded months in advance, and the loading itself is triggered by rehearsal freezes.
---

## The trait is seasonal, not constant

A wood frog caught in July and frozen in a laboratory dies. The same animal in November
survives. Nothing about its genome changed; what changed is a set of seasonal preparations that
take months and that the animal cannot improvise.

This has a practical consequence that runs through the rest of the book. When a paper reports
that wood frogs tolerate freezing to some temperature, the number is only meaningful with the
season attached. Spring frogs, having spent their reserves on winter and breeding, are
measurably less freeze-tolerant than the same population in autumn [@P20]. Freeze tolerance is
a state, maintained at cost, not a property.

## Four preparations

**Glycogen.** Through late summer the liver loads with glycogen, the storage polymer of
glucose. This is the fuel for the cryoprotectant surge in [chapter 4](ch04-glucose.html), and
it has to be in place before the first freeze because once the animal is frozen there is no way
to make more. More than 700 µmol per gram of liver is consumed in a single freezing episode
[@P60] &mdash; a figure that tells you the reserve must be at least that large.

**Urea.** Unlike glucose, urea accumulates before freezing rather than in response to it. The
animal conserves urine through autumn, letting plasma urea climb from around 10 mM in late
summer to 85 µmol/mL in hydrated winter animals and nearly 187 µmol/mL in animals held under
drier conditions [@P22] [#C15]. [Chapter 5](ch05-urea.html) is about why a waste product makes
a good cryoprotectant.

**Controlled dehydration.** Losing a modest amount of body water concentrates everything that
remains. It is a cheap way to raise the solute concentration of every compartment at once,
without synthesising anything.

**An antifreeze glycolipid.** Frozen wild Alaska animals carry one in muscle and organs
[#C20], identified in the same field study that produced the 193-day figure [@P19]. It is the
least-studied component of the frog's chemistry and the only one that is a lipid.

**Rehearsal freezes.** This is the strangest and most interesting one.

## Rehearsal

In early autumn the forest floor freezes at night and thaws by day. A frog in a shallow
hibernaculum goes through this cycle repeatedly before the ground freezes for good. It would
be reasonable to assume these shallow freezes are damage the animal has to absorb.

They are not. They are the trigger.

{{claim-box: C18}}

Glucose accumulates with each re-initiation of freezing [@P25]. Each cycle adds to the
cryoprotectant load, so an animal that has been through ten or fifteen autumn cycles enters
deep winter far better protected than one frozen once in a laboratory.

The field work makes the same point from the other direction, and the contrast is stark enough
to be worth a claim of its own.

{{claim-box: C05}}

Wild Alaska animals survive about two hundred days frozen [@P19]; laboratory freezing beyond
roughly two months is often fatal. Same species, often the same population. Repeated natural
cycling is the leading explanation for the difference, and if it is the right one, then every
laboratory protocol that cools once and holds is studying a less protected animal than the one
that lives in the forest.

:::key
The animal does not *tolerate* repeated freezing. It *requires* it. The rehearsals are how the
protection gets built, which means a laboratory protocol that cools once, straight down, is
not studying the same animal that lives in Alaska.
:::

## The model gets this half right

This is a good place to show a model failing, because it is more instructive than a model
succeeding.

The whole-frog simulator in this book was fitted to a single continuous freeze: the 1986
glucose time course [@P59]. It was never shown any data about repeated cycling. Asking it to
predict the cycling result is therefore a real out-of-sample test, of exactly the kind
[how to read this book](how-to-read.html) says a model has to pass.

{{figure: freeze_thaw}}

It half passes. Peripheral tissue &mdash; the muscle compartment &mdash; does accumulate more
glucose with cycling than with one long freeze, which is the right direction. Liver and heart
go the wrong way: the model has them *lower* after cycling, where the measurements report
substantially higher.

The reason is visible in the model's structure. In the simulator, each thaw lets glucose drain
back toward baseline and each freeze draws on a glycogen pool that is never replenished. So
cycling costs liver glucose rather than building it. The real animal evidently does something
the model does not represent: it either re-synthesises glycogen between cycles, retains glucose
through the thaw rather than clearing it, or up-regulates the glycogenolytic response with each
successive freeze so that later cycles are more productive than earlier ones.

:::gap
Which of those three it is, is not settled in this corpus. Distinguishing them needs liver
glycogen and glucose measured across several complete cycles in the same animals, with thaw
intervals long enough to see whether clearance or re-synthesis dominates. That measurement
would correct the model and would also tell a preservation engineer whether repeated cycling
is a loading protocol worth copying.
:::

You can run the comparison yourself. Set the cycle count to zero and note the peak values; set
it to three and compare.

{{lab: frog}}

## Why this matters outside the forest

Three transfers suggest themselves, and they are worth stating because they are concrete rather
than hand-waving.

**Loading takes time, and the frog spends it.** Every subzero preservation protocol in
[chapter 11](ch11-operating-room.html) has a loading phase: cryoprotectant is introduced
gradually, often through machine perfusion, before cooling begins. The frog's autumn is the
same operation on a scale of months. The question the field has not asked is whether the
*schedule* matters as much as the endpoint &mdash; whether stepped or cyclic loading produces
a better-protected organ than a single ramp to the same concentration.

**Conditioning may be more important than genotype.** The gap between Ohio and Alaska wood
frogs [#C02] is partly genetic and partly the number of rehearsals each animal has had. If
conditioning does much of the work, then the interesting target for engineering is not
"express a frog gene" but "put the tissue through the right sequence of states".

**The state is expensive and perishable.** Spring frogs are worse at freezing than autumn ones
[@P20]. Whatever the preparation consists of, it decays. Any translational scheme that depends
on a frog-like prepared state has to account for how long that state lasts.

:::caution
Several widely repeated details of autumn conditioning could not be confirmed during corpus
building: that feeding stops in the last week of August, that the liver swells to 10&ndash;15
per cent of body mass, that gastrocnemius mass falls 30&ndash;38 per cent, and that frogs go
through 10 to 15 autumn cycles specifically. They may be accurate; they are listed as
corrections E18 and E03 rather than used as premises here.
:::
