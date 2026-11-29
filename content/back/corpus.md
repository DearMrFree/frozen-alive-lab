---
title: The research corpus
slug: corpus
kind: back
kicker: Back matter
summary: Everything the book is built from, in one place and downloadable — literature, labs, parameters, corrections, funding, databases and the space track.
---

This is the data layer. Every table on this page is generated from a JSON file in the
repository's `data/` directory, and every one of those files can be downloaded with the button
above its table. The book, the figures and the simulators all read from these same files, so
there is no version of this material that is more authoritative than what you see here.

{{counts}}

Each collection uses stable identifiers. **P** for papers, **L** and **C** for laboratories and
companies, **V** for virtual-lab parameters, **E** for corrections, **F** for federal projects,
**S** for space-track items, **ST** for studies in the programme, and **C01**-style identifiers
for claims in the [evidence ledger](evidence.html). Those identifiers do not change, so a
citation to V29 will still mean the same gap in a year.

## Literature {#literature}

Every study the book draws on, with what was actually checked rather than what the title
promises. The **Status** column is the one to read: *Verified* means the primary source or an
authoritative page was opened during corpus building; *Partly verified* means the venue was
confirmed but some figures were not; *Not re-checked* means the entry came from a secondary
list and nobody has opened it.

{{table: literature}}

A BibTeX export of the whole collection is at [corpus.bib](corpus.bib). It carries the
verification status in each entry's note field, deliberately, so that nobody cites a
not-re-checked paper from this corpus without being told.

## Laboratories, institutes and companies {#labs}

{{table: labs}}

## Principal investigators {#contacts}

Contact routes taken only from official institutional pages or from corresponding-author lines
in papers, on a single date. Addresses are lightly obfuscated here against scraping.

:::caution
People move, retire and die, and this corpus caught several affiliation changes that were
already stale in the materials it was built from. Verify any contact before using it. Where a
lead is deceased or retired, the entry says so and gives a departmental route instead.
:::

{{table: contacts}}

## Virtual-lab inputs {#inputs}

The measured parameters and validation datasets the simulators run on. Two rows are not data
but gaps: **V29**, the solute permeabilities that have never been measured in this species,
and **V30**, the transport parameters for every organ except liver. Both block work described
in [chapter 14](ch14-virtual-lab.html), and both are first-year studies in
[chapter 15](ch15-programme.html).

{{table: vl_inputs}}

## Preservation records {#benchmarks}

{{table: benchmarks}}

## Corrections {#corrections}

Thirty-eight corrections to the materials this book was built from: an earlier interactive
workbench, a chapter outline, a bibliography, a technical specification, and a protocol
compendium.

This table is published rather than quietly applied, for three reasons. Readers who have those
earlier documents need to know what changed. Anyone citing this book should be able to see
which of its corrections are judgement calls rather than clear errors. And a field whose
citations have measurably drifted [#C49] is better served by a visible repair log than by a
silently improved text.

{{table: errata}}

Severity is this book's own judgement. *High* means the error would mislead someone building
on it &mdash; a result attributed to the wrong paper, placeholder values presented as data.
*Medium* means a figure or framing that overstates what a source says. *Low* means a detail
worth fixing that misleads nobody.

## US federal projects {#federal}

Active and recently ended awards relevant to this work, as of 28 November 2026. Recently ended
awards are included on purpose: they show where the field's attention was, and when it moved.

{{table: federal_projects}}

{{table: funding_programs}}

## Space track {#space}

{{table: space_track}}

## Databases and datasets {#datasets}

{{table: datasets}}

## Citizen-science programmes {#citsci}

{{table: citizen_science}}

## Stanford collaborators proposed {#stanford}

Names and roles from the founders' own compendium, graded unverified because this corpus did
not confirm them against official profiles. Contact details are deliberately omitted from the
public build; the entries are here as a record of who the programme intends to approach and
why.

{{table: stanford_directory}}

## Using the corpus elsewhere

Everything here is plain JSON with stable keys. To pull the whole corpus into your own work:

```bash
curl -O https://space.research.university/data/literature.json
curl -O https://space.research.university/data/claims.json
```

Or clone the repository and read `data/` directly. The schema is whatever the files say: there
is no separate specification to fall out of date, and every consumer in this project &mdash;
the book, the figures, the simulators, the daily agent &mdash; reads the same files.

If you find an error, the corrections table above is where it will end up. That is an
invitation.
