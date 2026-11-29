---
title: How to read this book
slug: how-to-read
kind: front
kicker: Front matter
summary: What the grades mean, what the models can and cannot do, and the places where this book is weakest.
---

A textbook that only reports findings teaches students that science is a list of facts. This
one reports findings *and* how firmly each is held, because the second part is the part that
transfers. A reader who finishes it should be able to look at any claim in any paper and ask
the three questions this book asks on every page: who measured that, under what conditions,
and what would have to be true for it to be wrong.

## The five grades

Every substantive claim carries a grade from the [evidence ledger](evidence.html). The grade
is about the strength of the evidence in this corpus, not about how interesting the claim is.

| Grade | What it means | How the text treats it |
|---|---|---|
| **Established** | Several independent measurements, or one definitive study with nothing contradicting it | Stated plainly |
| **Supported** | One good study, or several consistent but partial ones | Stated with its source attached |
| **Contested** | Sources disagree, or the field is still arguing | Both sides given |
| **Unverified** | In the earlier materials or secondary sources, no primary source confirmed | Named as unverified, never used as a premise |
| **Open** | Nobody knows | Written as a research question |

When you see [#C19] inline, that is a claim reference; hovering shows the grade and the claim.
A box like the one below pulls a claim in full:

{{claim-box: C32}}

That one is worth looking at closely. The 40 per cent figure is correct and the protein does
what the sentence says. But in the materials this book was built from, it was attributed to the
wrong paper &mdash; to a 2013 study of insect cells rather than to the 2019 study that actually
measured it. Both papers are real; both findings are real; the citation was crossed. A reader
chasing the number would have found the wrong experiment. There are [thirty-eight such
corrections](corpus.html#corrections) in the corpus, and listing them is not an attack on the
earlier work. It is what maintaining a corpus looks like.

## What the simulators are, and are not

:::method
Each instrument in this book runs the same code twice: once in JavaScript in your browser, and
once in Python in `labcore/`. A test in `tests/test_parity.py` runs both on identical inputs
and fails the build if they disagree beyond one part in a million. A second test,
`tests/test_models.py`, checks that the models still reproduce the published measurements they
were calibrated against. Neither test can tell you the models are right about biology.
:::

A model earns trust in exactly one way: by predicting something it was not fitted to. The
whole-frog model in [chapter 4](ch04-glucose.html) was fitted to one glucose time course from
1986. It was then asked to predict what repeated autumn freeze-thaw cycles do to glucose in
different tissues &mdash; a measurement made thirty years later, which the model had never
seen. It got the direction right for muscle and wrong for liver and heart. That failure is
plotted in the chapter rather than omitted from it, because a model's failures are where its
assumptions become visible.

Three limits apply to every instrument here:

1. **No viability output.** None of these models predicts whether a cell or an organ survives.
   They compute physical and chemical state: volumes, concentrations, ice fractions, melting
   points. Survival depends on membrane chemistry, protein denaturation, ischaemia and
   reperfusion injury, none of which is in these equations. An earlier version of this project
   displayed a "viability %" from hand-set constants. It was removed; it was a number with
   nothing behind it.
2. **Measured, fitted, assumed.** Every parameter is labelled as one of the three. Measured
   parameters come from the literature with an identifier such as V01. Fitted parameters were
   tuned to published data, and the fitting script is in the repository. Assumed parameters are
   guesses, chosen to be reasonable, and changing them changes the answer.
3. **Extrapolation is silent.** Move a control away from the conditions the model was
   calibrated at and nothing will warn you except the caption. The instruments say so where
   they can.

## Where this book is weakest

An honest textbook names its own soft ground. Four places:

- **The translational premise is a bet, not a finding.** [#C43] No wood frog protein has been
  tested in mammalian cells in any study in this corpus. The protocols that actually preserve
  mammalian organs today use synthetic agents and machine perfusion. The frog is an inspiration
  and a proof that the problem is solvable, not yet a source of working parts.
- **The thaw is nearly unexplored.** [#C23] What restarts a heart that has been stopped and
  frozen for months is unknown. It is the most interesting question in the book and the one
  with the least literature behind it.
- **Organ-level parameters barely exist.** [#C10] One tissue, liver, has measured transport
  parameters. Kidney, heart and brain &mdash; the organs anyone would want to preserve &mdash;
  have none.
- **Some widely repeated numbers were wrong or are still unsourced.** The '40-to-60-fold glucose
  rise within five minutes' turned out, in the primary paper, to be about tenfold at four
  minutes and about a hundredfold over hours [#C14]. The four-to-six-hour donor heart is still
  untraced [#C59]. The [verification log](verification.html) records how each was checked.

## Conventions

Citations look like [@P19] and lead to the [bibliography](bibliography.html), where each entry
carries what was actually checked. Parameters look like V01 and lead to the [virtual-lab
inputs](corpus.html#inputs). Labs look like L19, studies in the research programme like ST04,
and corrections like E03. Temperatures are Celsius. Concentrations follow the source: µmol/mL
for blood, µmol/g wet mass for tissue, molar or osmolal for solutions. Where a source gives a
mean and a spread, both are kept; where it gives one animal, the text says one animal.

One more convention, and it matters more than the rest. This book never writes "studies show"
or "it is believed". Someone measured something, somewhere, under conditions, and either that
can be named or the sentence should not be written.
