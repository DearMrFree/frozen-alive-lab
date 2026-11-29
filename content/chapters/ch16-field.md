---
title: The state of the field
slug: ch16-field
kind: chapter
number: 16
kicker: Part V · The laboratory
summary: Who works on this, who used to, where the money goes, and why a corpus like this one needed building now rather than in ten years.
---

## A field in transition

Science is done by people in buildings with grants, and those three things change. For wood
frog freeze tolerance, all three changed recently and in the same direction.

{{claim-box: C49}}

Kenneth Storey, whose laboratory at Carleton University produced the defining work on this
animal across four decades &mdash; the cryoprotectant biochemistry, the novel freeze genes, the
enzyme regulation, the epigenetics &mdash; died in 2025. Most of the molecular findings in this book come from that one laboratory
and have not been independently replicated [#C56].

This is not a eulogy, though the work deserves one. It is a statement about the structure of
the field. A research area that was substantially carried by two groups, one of which has closed, is an area where institutional memory is leaving faster than it is being written
down.

:::note
The practical consequence appears in this book's own corrections table. Several errors in the
materials this project started from were not careless &mdash; they were the kind of drift that
happens when findings are passed along in review articles and talks rather than re-read at the
source. A field with fewer active practitioners drifts faster.
:::

## Who is still here

{{table: labs}}

The map, read across that table, has a clear shape.

**The frog biochemists** are the thinnest layer. The Carleton lineage continues through former
students. The Ohio ecophysiology group's current status was not re-confirmed during corpus
building. A Waterloo group works on wood frog immunity rather than freezing. A Russian
institute works on the Siberian salamander [@P40].

**The preservation engineers** are the thickest layer and growing: Boston, Minnesota, Berkeley,
Texas, Romania, Cambridge, plus companies. This is where the money and the recent results are
[#C39] [#C38].

**The hibernation pharmacologists** are a third cluster, with their own funding and their own
space-agency interest [@S04].

These three communities read different journals and go to different meetings. One thing a
corpus like this can do is sit in between them.

## Where the money goes

{{figure: funding_timeline}}

{{claim-box: C48}}

Every active federal award in this corpus funds engineering, chemistry or pharmacology:
low-toxicity cryoprotectants, electromagnetic rewarming, bacterial ice nucleators, isochoric
supercooling, hibernation drugs, ambient-temperature stabilisation. The only active award
involving wood frogs studies disease ecology.

:::caution
This is an absence-of-evidence claim, from two databases searched on one date. It is graded
supported rather than established for that reason, and the agent that maintains this book
re-runs the search. If a new award appears, the claim changes.
:::

{{table: funding_programs}}

The programmes worth watching are listed above. Agency interest in biostasis is real and
recent &mdash; a completed defence programme on pausing biological processes, several
health-agency programmes on preserving tissues and ending cold-chain dependence &mdash; and
none of it is aimed at the comparative biology.

## The databases, and what is missing from them

{{table: datasets}}

Three observations from that table matter more than the rest.

**The genome is unannotated** [#C35]. The assembly exists and is public; gene models are lifted
over from the common frog. For the best-studied freeze-tolerant vertebrate, that is
infrastructure debt.

**The gene accessions were wrong, and are now fixed.** The founders' earlier materials gave
AY100690 for li16. A live query from Claude Science on 29 November 2026 showed that AY100690 is
fr47; li16 is AF175980 (UniProt Q9DG71) and fr10 is U44831 (Q91335) [@D06]. A pipeline wired to
the earlier materials would have pulled the wrong transcript. The correction is E39, and the
episode is the argument for keeping accessions in data files that machines check, rather than in
prose that people copy.

**Nothing links the communities' data.** Spaceflight omics sit in one repository, sequence data
in another, occurrence records in a third, and the preservation literature in a fourth. Nothing
joins them.

{{lab: api}}

The console above queries all of them live. It is the most direct demonstration of the gap: the
same question has to be asked four different ways in four different places.

## Why build the corpus now

Four reasons, and they compound.

**The laboratory that knew the most has closed** [#C49]. Tacit knowledge &mdash; which measurements are
reliable, which figures were always shaky, what was tried and failed &mdash; does not survive
in papers. It survives in people, until it does not.

**The citations have already drifted.** Thirty-eight corrections in one small corpus, several
of them in widely circulated materials, including a result attributed to the wrong paper for
years [#C32]. That is what drift looks like before anyone notices.

**The engineering is accelerating** [#C39] [#C38]. The preservation field is producing results
faster than the biology is being consolidated. If the frog has anything to offer, the window
in which it is still worth asking is open now.

**The tools are better than the field's.** Machine-readable corpora, parity-tested models,
automated literature monitoring: none of this was available when this field was founded. A
small group with good tooling can now do something a large group could not do in 1990 &mdash;
hold the whole literature in one consistent, checkable structure.

:::key
This book's most defensible contribution is not a new measurement. It is a maintained,
graded, machine-readable account of what a field knows and does not know, at a moment when
the field is between generations. Everything else in the programme is contingent; that part is
already done and already useful to anyone else working here.
:::
