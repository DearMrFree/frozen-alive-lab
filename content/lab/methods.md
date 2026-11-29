---
title: How this lab works
slug: methods
kind: lab
kicker: Method and integrity
summary: What "AI-enabled" means here, in practice. One source of truth, five grades, one rule for every automated process, and a public record of every change.
---

## One source of truth

Everything this lab publishes is generated from the JSON files in the repository's `data/`
folder: the textbook, this website, the PDF editions, the figures, the atlas, the simulators'
parameters and the funding case. There is no second copy of a number to drift out of step. If
a figure on this site disagrees with the ledger, the site is wrong, and the build is what makes
that impossible.

The ledger holds {{n:claims}} graded claims, {{n:literature}} studies each with what was actually checked,
{{n:vl_inputs}} measured parameters, {{n:errata}} published corrections and the {{n:studies}} studies of the research
programme.

## Five grades

| Grade | Means | How the lab uses it |
|---|---|---|
| **Established** | Several independent measurements, or one definitive study with nothing against it | Stated plainly |
| **Supported** | One good study, or several consistent but partial ones | Stated with its source |
| **Contested** | Sources disagree | Both sides stated |
| **Unverified** | Repeated in earlier materials or secondary sources; no primary source found | Named, never used as a premise |
| **Open** | Nobody knows | A research question, usually with a study attached |

A chapter, a programme page or a funding paragraph cites claims by identifier, and the build
attaches the grade. Nothing can be written more confidently than its claim allows.

## The rule for every automated process

**The agent proposes. A person disposes.**

Four AI systems work in this lab: Claude, which maintains the corpus, the textbook and this
site; Claude Science, which runs the computation and the database retrievals on the founders'
machine; the daily research radar; and an independent verifier that grades claims without
seeing the lab's grades. Any of them may search, compute, draft and propose. None may mark a
source verified without its primary text, change a measured parameter or regrade a claim
without the change being recorded with what it replaced. The [people](people.html) page lists
each system's permissions.

## Verification

Claims are checked in passes, and every pass is logged: who checked, what, how and what
changed. The first independent pass, on 28 November 2026, reworded ten claims to what their
primary sources actually say, regraded fourteen, added ten, and confirmed the genome record, the
federal award landscape and the citizen-science counts by live query. Where the independent
verifier was wrong (it reported no genome assembly because its access was refused), the log
says that too. See the [verification log](verification.html).

## Computation

Every model that runs in the browser exists twice, in Python and in JavaScript, and a test
fails if the two disagree by more than one part in a million. Every parameter is labelled
measured (with its source), fitted (with the script that fitted it) or assumed. The models
compute physical and chemical state; they never output a survival or viability estimate,
because survival depends on things the equations do not contain.

Heavier engines run server-side. The first, a Stefan heat-transfer and Kedem–Katchalsky
membrane-transport engine built in Claude Science, was re-run in this repository and reproduced
its outputs to fifteen significant figures. It is labelled provisional until its parameters are
recalibrated to primary data. See [the Claude Science workbench](claude-science.html).

## Maintenance

Every day at 06:12 UTC the research radar searches the literature under all three of the
species' names (*Lithobates sylvaticus*, *Rana sylvatica* and *Boreorana sylvatica*), scores
what it finds against the corpus, writes a dated sweep to the repository and opens an issue if
anything bears on a claim. A founder reads it and decides. The [updates](updates.html) page shows
every sweep.

## Ethics and approvals

No wet-lab study starts before its approvals are in hand: an institutional animal care and use
protocol for amphibian and mouse work, state collection permits, amphibian disease biosecurity,
institutional review board approval for any human tissue, and payload safety review for
spaceflight. Human, mouse and amphibian work never share a bench, a cryorack or a specimen
prefix. Endpoints are registered before data collection, and negative results are published.
Bench procedures are deliberately absent from this site: the protocol of record is the approved
document, not a web page.

## Reuse

The corpus, the models and the text may be reused with attribution. The findings summarised
here belong to the researchers who made them, each cited, and the [bibliography](bibliography.html)
records how thoroughly each was checked.
