---
title: The Claude Science workbench
slug: claude-science
kind: lab
layout: wide
kicker: Instruments · computation
summary: What Claude Science, running on the founders' machine, retrieved and built for this lab — the verified database record, a corrected gene accession and a Stefan + Kedem–Katchalsky freezing engine — and how its first protocol comparison should and should not be read.
---

Claude Science is the lab's computational workbench. It runs on the founders' own machine with
access to scientific databases and a local Python environment, and on 28–29 November 2026 it did
three things this lab now depends on.

## 1. It verified the database record

Every accession below was retrieved live from NCBI, UniProt or AlphaFold DB, not quoted from
memory or from earlier materials.

| Record | What came back |
|---|---|
| Genome | GCA_028564925.1 (aRanSyl1.merge), chromosome level, 5.15 Gb, scaffold N50 611 Mb, **no annotation** [#C35] |
| Freeze-responsive genes | fr10 UniProt Q91335 (EMBL U44831) · li16 Q9DG71 (AF175980) · fr47 Q8JGN4 (AY100690) |
| Sequence archive | 818 SRA runs across 17 BioProjects; 201 UniProtKB entries [#C54] |
| Predicted structures | AlphaFold pLDDT: Fr10 52.3 · Li16 77.6 · Fr47 50.5, against 86.6 for human GLUT2 [#C52] |

## 2. It caught a wrong accession

The founders' earlier specification gave GenBank AY100690 for li16. It is fr47. li16 is
AF175980. Any pipeline built from the specification would have pulled the wrong transcript for
the gene at the centre of the translational thesis. The correction is E39; the genome query was
then repeated independently in the lab's own browser on 28 November and agreed.

## 3. It built a freezing engine and ran five protocols

{{figure-cs: cs_protocols}}

The engine couples an enthalpy-method Stefan heat-transfer solver, with controlled nucleation
and the recalescence exotherm, to Kedem–Katchalsky membrane transport for the cells in each
layer of tissue. It was re-run in this repository and reproduced its outputs to fifteen
significant figures. The code is in `engines/claude_science/` and one arm at a time can be run
through the lab server at `POST /api/engines/stefan-kk`.

{{engine-runs}}

## How to read it

Three results are worth taking to the bench, as hypotheses:

- **Supercooling is categorically different from partial freezing.** With no ice, cells stay
  near 0.8 of their starting volume; every freezing arm drives them to about 0.35 and holds them
  there for the whole storage period.
- **Hold temperature barely changes the osmotic endpoint.** −10, −15 and −18 °C end within 0.03
  of each other in relative cell volume. If one protocol beats another in the published
  partial-freezing work, the reason is something this model does not contain: ice structure,
  mechanics or reperfusion.
- **Scale, not chemistry, is the organ problem.** A 300 µm slice follows its bath within half a
  degree; a 10 mm sphere lags by 5.7 °C on rewarming. A protocol validated on slices will not
  transfer to a whole organ without being re-derived.

And three reasons not to quote its numbers yet:

- It was validated against the earlier compendium, including a "40–60-fold glucose surge" that
  the primary paper does not support [#C14] and kinetic targets that are unconfirmed [#C07].
  Correction E46 records this.
- Its membrane and thermal constants are literature ranges for mammalian cells and soft tissue.
  Wood frog liver values exist and should replace them; no other wood frog tissue has been
  measured (V29, V30).
- "Hours below threshold" uses an assumed shrinkage limit of 0.4 with no measured support. It
  is a threshold-crossing time, not a survival estimate.

Recalibrating the engine to Storey & Storey (1985, 1986) and Larson et al. (2014), and then to
the lab's own permeability measurements, is study ST08.

{{figure-cs: cs_validation}}

## What Claude Science proposed next

Its capability map ranked the next steps by value for effort: the coupled solver (done), a
disorder and structure triage of Fr10, Li16 and Fr47 (now study ST12), triage and reanalysis of
the 17 BioProjects (ST11), an ice-recrystallisation and cocktail optimiser calibrated to the Fr10
grain-size result, a dated table of open federal solicitations, and rebuilding the original
workbench over the validated engines. It also listed the configuration it lacked: a GPU compute
target for structure prediction and molecular dynamics, literature-API credentials, and a saved
cryobiology profile so that each session does not re-derive the parameter set.
