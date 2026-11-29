---
title: The research programme
slug: ch15-programme
kind: chapter
number: 15
kicker: Part V · The laboratory
summary: Ten studies, each closing a named gap, with the gates that decide whether the next one happens — including the gate that would end the programme.
---

## Choosing what to do first

A new laboratory's hardest decision is not what is interesting. It is what is both interesting
and *blocking*: the measurement whose absence stops several other things from being possible.

This programme is ordered on that principle. Each study names the gap it closes, and the gaps
come from the evidence ledger and the virtual-lab inputs rather than from enthusiasm. Three
studies are in silico or field work that cost almost nothing. Three are bench work with frog
tissue. One is the mammalian test the whole translational thesis rests on. One is the mouse
study. One is a spaceflight payload. One is the question the founders asked on the first
night.

{{table: studies}}

## The gates

Phases are separated by gates, and a gate is a commitment made in advance about what would
make the programme stop or change.

:::key
**Gate A**, after ST01&ndash;ST03: single-tissue baselines reproduce published values with
tight variance before any mouse work begins.

**Gate B**, after ST06: a frog protein or frog-inspired mixture beats its matched control in
mammalian cells in at least two independent runs.

**Gate C**, after ST07: preserved mouse organs beat static cold storage on endpoints
registered before the first animal &mdash; or the translational thesis is wrong and the
programme says so.
:::

Gate B is the one that matters most, because it can fail cleanly. If frog proteins do nothing
in mammalian cells [#C43], the thesis that produced this venture needs rewriting. Finding that
out in year one with a cell-culture experiment is cheap. Finding it out in year five, after
mouse colonies and hardware, is not.

:::note
A gate only works if it is written down before the data arrive. A criterion invented after the
result is a rationalisation. These three are in `data/studies.json`, in the repository's
history, with timestamps.
:::

## What the first year buys

The three cheapest studies close the three gaps that currently block the simulator and the
programme.

**ST01 and ST02** fill V29 and V30. Without them, the virtual lab can model one organ of one
species, and the organs the programme actually wants &mdash; kidney, heart, brain &mdash; are
guesses wearing liver's parameters [#C10]. These use published methods on tissue the programme
will be collecting anyway.

**ST04** attacks the restart [#C23]. It is the most scientifically interesting question in the
book, it needs an electrophysiology rig rather than a cryogenic facility, and it is the
founders' own question from the first evening.

**ST08** is the model's own validation: fit to one dataset, predict two others, publish the
failures. It costs compute and attention.

**ST09** is the citizen-science layer, which is seasonal and runs in parallel with everything
else.

## Standing rules

Three rules apply to every study, and they are in the data file rather than in anyone's
memory.

**Approvals before work, and streams never mix.** Amphibian, mouse and human tissue each carry
their own oversight: an institutional animal protocol and state permits for wild-caught frogs;
animal and biosafety approvals for mice and any recombinant material; and for human tissue, a
*formal* determination rather than a self-declared exemption, with a material transfer
agreement confirming that the original consent covers this use. The three streams get separate
benches, separate cryoracks and separate specimen prefixes. The programme holds human ALS
brain tissue from earlier work, which makes this a live constraint rather than a formality.

**Endpoints registered before data.** Any comparison the programme intends to publish has its
endpoints and analysis plan fixed in advance. This is the difference between a result and a
story.

**Negative results published.** A gate that fails is a finding. The field has a thin
literature on what does *not* work in this area, and a small group can contribute there as
usefully as anywhere.

## Who to work with

No single laboratory can do all of this, and several of the required techniques live in
groups that already exist.

{{table: labs}}

The programme's realistic collaboration map, by need:

- **Transport measurements** (ST01, ST02): groups that do cryomicroscopy and calorimetry on
  tissue &mdash; the Minnesota and Berkeley lineages that produced the original liver
  parameters [@P63].
- **Frog proteins** (ST06): the Carleton and Ottawa groups that cloned and characterised them
  [@P16; @P32], and the polymer chemists who make synthetic comparators.
- **Organ preservation** (ST07): the Boston partial-freezing and supercooling groups, whose
  protocols are the comparator anything new must beat [@P43; @P53].
- **Space payload** (ST10): the one active project linking subzero preservation to spaceflight
  [@S06].
- **Citizen science** (ST09): the established volunteer networks, joined rather than
  duplicated.

{{table: contacts}}

:::caution
People move, and this corpus has already caught several affiliation changes that were stale in
the founders' earlier materials. Contact routes above came from official institutional pages
or corresponding-author lines, on a single date. Verify before writing to anyone.
:::

## What this costs, roughly

The cost tiers in the studies table are deliberately coarse: under 25 thousand dollars, 25 to
250 thousand, and above 250 thousand. Precision here would be false. What the tiers show is
the shape of the thing.

Five studies are in the lowest tier or the middle of the second. The expensive ones &mdash;
the mouse study and the spaceflight payload &mdash; both sit behind gates. A programme that
never passes Gate B never spends that money, which is the point of ordering it this way.

:::voice
"If we don't lay the first brick, there won't be anything else built. That's how the world's
been working. We build upon others."
:::

The bricks, in order: the two permeability measurements, the kidney baseline, the thaw
experiment, and the mammalian protein test. Everything beyond those is contingent on what they
say.
