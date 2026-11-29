---
title: Stopping without cold
slug: ch12-pharmacology
kind: chapter
number: 12
kicker: Part IV · Translation
summary: A competing route to the same destination. If a drug can induce the hypometabolic state the frog reaches by freezing, the cold becomes optional — and the frog becomes a reference rather than a source.
---

## A different hypothesis

Everything so far has treated cold as the instrument. Lower the temperature, slow the
chemistry, manage the ice.

There is a second hypothesis in this field, and it is advancing quickly: that the valuable
state is **metabolic arrest itself**, that cold is merely one way of inducing it, and that
drugs might be another.

{{claim-box: C41}}

Two results anchor it. Whole-organism screening in *Xenopus* identified an existing drug,
SNC80, that rapidly and reversibly slows metabolic and physiological activity while preserving
tissue viability [@P62]. And a preprint describes screening the PI3K-mTOR axis to find a dual
inhibitor that reversibly pauses embryonic stem cells at ambient oxygen and holds mouse embryos
in arrest for 8.5 days; combined with a mitochondria-targeted hydrogen sulfide donor, the
two-component flush reduced structural injury in a rat liver transplantation model [@P61].

Note what the second one is: a **flush**, compatible with existing preservation protocols. Not
a new machine, not a new cold chain. A solution you already have a step for.

:::caution
That result is a preprint, not peer-reviewed work, and this book grades it accordingly. It is
included because it is recent, directly on point, and comes from a laboratory the founding
team had already identified as the closest aligned group at Stanford.
:::

## Why this competes with the frog

If arrest can be induced chemically at or near normal temperature, then several of the frog's
hardest problems disappear rather than being solved:

- No ice, so no nucleation control, no recrystallisation, no osmotic excursion.
- No molar cryoprotectant, so no toxicity ceiling.
- No rewarming problem, which is the step that defeats vitrification at organ scale.

The frog's entire apparatus exists to make *freezing* survivable. Remove the freezing and much
of the apparatus is unnecessary.

:::key
A book arguing for the wood frog has to take this seriously rather than route around it. The
pharmacological approach could make the frog's specific chemistry irrelevant while vindicating
its central insight &mdash; that a vertebrate body can be stopped and restarted. It would be a
strange kind of defeat: the thesis confirmed, the mechanism bypassed.
:::

## Where the frog still has something

Three arguments survive that comparison, and they are the honest residue.

**Duration.** The demonstrated drug-induced arrests are days. The frog does two hundred.
Whether pharmacological arrest scales to months is unknown, and at some duration the slow
degradation processes that cold suppresses &mdash; and that drugs do not &mdash; become
binding.

**The restart.** A drug that induces arrest must also permit recovery, and the recovery is the
dangerous part [#C23]. The frog's anticipatory antioxidant strategy [#C25] is a solution to
the reperfusion problem that applies whether the arrest was thermal or chemical. That transfers
regardless.

**The combination.** The frog uses hypometabolism *and* cold *and* cryoprotectants *and*
anticipatory defence. The most likely successful protocol is also a combination, and the frog
is the only worked example of all four in one organism.

## The pattern across the funded work

Look at what agencies are actually paying for and the picture is consistent.

{{figure: funding_timeline}}

{{table: federal_projects}}

Every active award in that list funds engineering or pharmacology: low-toxicity
cryoprotectants, electromagnetic rewarming, ice-nucleating proteins, isochoric supercooling,
hibernation drugs, ambient-temperature stabilisation.

{{claim-box: C48}}

No active US federal award funds basic wood frog freeze-tolerance biology. The single active
award that involves wood frogs studies disease ecology [#C50].

Two readings are available, and a reader should hold both. The pessimistic one: the field
tried the biology and moved on because engineering works better. The optimistic one: funding
follows translational proximity, the basic biology was done by one laboratory whose founder
died in 2025 [#C49], and nobody has picked it up.

This corpus cannot decide between those. What it can say is that the biology is unfinished
&mdash; [#C23] is open, V29 and V30 are empty, the genome is unannotated [#C35] &mdash; and
unfinished is different from exhausted.

## Where a small team fits

Taking the funding map seriously, a two-person venture should not try to out-engineer
laboratories with 30-million-dollar centres and decades of perfusion expertise.

What is actually unoccupied:

- **The measurements nobody has made.** V29 and V30 are small, cheap and blocking. They are
  blocking *this book's own simulator*, which is a concrete demonstration that they matter.
- **The thaw.** ST04 needs an electrophysiology rig and frogs.
- **The mammalian test of frog proteins.** ST06 is the experiment the whole translational
  literature assumes and nobody in this corpus has run.
- **The corpus itself.** Maintained, graded, machine-readable. That is what this repository is,
  and it has value to everyone else in the field independent of any wet-lab result.

:::note
There is a reasonable argument that the fourth item is the most valuable thing a small team
can produce in its first year, and it costs almost nothing but attention. A field whose
main laboratory has closed [#C49] needs its literature organised more urgently than it needs
one more pilot experiment.
:::
