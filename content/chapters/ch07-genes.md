---
title: Three genes nobody else has
slug: ch07-genes
kind: chapter
number: 7
kicker: Part II · The chemistry
summary: fr10, li16 and fr47 have no known relatives outside frogs. They are the most direct translational lead in the book, and the evidence behind them is thinner than its reputation.
---

## Genes without ancestors

Most genes have relatives. You find a sequence, search a database, and homologues appear across
the tree of life, which tells you roughly what the protein does.

Three wood frog genes do not do that.

{{claim-box: C31}}

**li16**, **fr10** and **fr47** are induced by freezing and have no known homologues outside
frogs [@P09; @P10; @P23]. For a book about translating frog biology into medicine, these are
the obvious candidates: discrete, cloneable, apparently purpose-built.

They are also where the evidence needs the most care, because their reputation has outrun their
measurements.

## Fr10: the one with a measured function

Fr10 is secreted. Its function has been measured directly.

{{claim-box: C32}}

At 30 µM, Fr10 reduces mean ice-crystal grain size by 40 per cent in a splat assay; its melting
temperature is 50.8 °C [@P32].

That assay measures **ice recrystallisation inhibition**, and it deserves a paragraph because
it is the single most transferable idea in this chapter. Recrystallisation is not freezing. It
is what happens to ice that has already formed: over hours and days, large crystals grow at the
expense of small ones, because large crystals are thermodynamically favoured. The total amount
of ice does not change. The *size distribution* does, and big crystals do mechanical damage
that small ones do not.

For an animal frozen for two hundred days, recrystallisation is arguably a bigger threat than
the original freezing. Freezing happens once, over a day, and the animal controls it. Ostwald
ripening happens continuously, for months, unsupervised.

:::key
An ice-recrystallisation inhibitor does not stop ice forming. It stops the ice that has formed
from becoming dangerous while you are not watching. For long-term storage, that is the property
you want.
:::

This idea has already crossed over independently of the frog. Synthetic polymers that mimic
antifreeze proteins are used to improve the cryopreservation of red cells and cell lines
[@P42], and small-molecule inhibitors have been commercialised for cell therapies. Fr10 arrives
in a field that already knows what to do with it.

:::caution
The 30 µM / 40 per cent result is from the 2019 thermal-biology paper [@P32], **not** from the
2013 insect-cell study [@P16]. In the working materials behind this book it was attributed to
the 2013 paper, which is a different experiment with a different readout. Correction E03. A
reader who chased the citation would have found the wrong figure in the wrong paper, which is
how miscitations propagate.
:::

## Li16: the intracellular one

Li16 is membrane-associated and intracellular. It encodes a protein of 115 amino acids;
transcript rises 3.7-fold and protein 2.4-fold after 24 hours of freezing [@P09]. It responds
strongly to anoxia and less strongly to dehydration, which suggests its trigger is the oxygen
loss rather than the ice.

:::caution
Earlier materials describe Li16 as "a 16 kDa protein". The name comes from the cloning, not
from the mass; the source reports 115 amino acids, which is around 13 kDa. Correction E04. A
small thing, but the kind of small thing that ends up in a grant application.
:::

## Fr47: the big one, least understood

Fr47 is the largest of the three and the most broadly expressed: up with freezing in heart,
lung, liver, skeletal muscle, kidney and testes, and also with anoxia and dehydration [@P23].
Its sequence predicts membrane association and a possible SH3-domain interaction. What it
actually does is unknown.

:::caution
Earlier materials call Fr47 a "ubiquitous sympathetic-profile protein" whose tissue
distribution "mirrors sympathetic fight-or-flight organ distribution". That phrasing appears
in no source checked here, and the tissue list is simply the list of tissues examined.
Correction E05.
:::

## The experiment the whole thesis rests on

Here is the translational question, stated plainly: do these proteins protect cells that are
not frog cells?

{{claim-box: C33}}

One study has asked. Fr10 and Li16 were expressed in silkworm BmN insect cells, and survival of
freezing at &minus;6 °C improved by a reported 1.7-fold and 1.8-fold [@P16].

Read what that is and is not. It is a real demonstration that these proteins function outside
their own species and outside their own cell type &mdash; genuinely encouraging. It is one
study, in insect cells, with fold-change figures this corpus has not re-checked, at a single
temperature.

{{claim-box: C43}}

No study in this corpus has tested a wood frog protein in a mammalian cell. That is study ST06
in [the research programme](ch15-programme.html), and until it is done, the sentence "express
the frog's proteins in a human organ" is a hypothesis with one insect-cell data point behind
it.

:::gap
ST06 is not difficult. Express Fr10 and Li16 in a mammalian line under the appropriate
biosafety registration, add purified Fr10 as an extracellular additive, and compare against a
synthetic ice-recrystallisation inhibitor and against glucose and urea alone. The reason it
matters is that it can fail cleanly. If frog proteins do nothing in mammalian cells, the
translational thesis of this whole venture needs rewriting, and it is better to learn that in
year one than in year five.
:::

## Regulation that runs backwards and forwards

The genes are only half the story. The other half is how a frozen animal controls gene
expression at all.

{{claim-box: C34}}

Histone methylation, demethylation and acetylation all change across the freeze-thaw cycle in
kidney and brain [@P51; @P52; @P55]. The pattern is reversible: marks go on with freezing and
come off with thawing.

This is a coherent picture of how a cell shuts down safely. Rather than degrading transcripts
and rebuilding them, the animal packs chromatin into a state where the wrong genes cannot be
read, holds it there for months, and unpacks it in spring. Nothing is destroyed; everything is
suspended.

Combined with the post-translational enzyme control in [chapters 5](ch05-urea.html) and
[6](ch06-anaerobic.html), a consistent principle emerges: **the frog's adaptations are mostly
regulatory, not structural.** The same genes, the same proteins, reversibly repositioned.

:::note
Which, for translation, is a double-edged finding. A regulatory state cannot be cloned. But a
regulatory state is also, in principle, something a drug can induce &mdash; and that is exactly
the bet the pharmacological approaches in [chapter 12](ch12-pharmacology.html) are making.
:::

## The unannotated genome

One structural point, and it is a gap large enough to be an opportunity.

{{claim-box: C35}}

A wood frog reference genome exists, GCA_028564925.1, assembled and public. It is not
annotated. Researchers who need gene models lift them over from the common frog, *Rana
temporaria* [@P56].

For the best-studied freeze-tolerant vertebrate on Earth, that is a strange state of affairs.
Annotation is not a research frontier; it is infrastructure, and it is the kind of thing a
well-organised consortium, or a sufficiently motivated pair of founders with compute, could
simply do. It would make every subsequent molecular question easier.

{{lab: api}}

The console above will query the live sequence databases. Try `txid45438[Organism] AND fr10` in
NCBI Nucleotide, and see how little comes back.
