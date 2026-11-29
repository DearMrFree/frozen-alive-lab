---
title: What has changed
slug: updates
kind: back
kicker: Back matter
summary: The living-book log. What the daily sweep found, what a human decided, and the rule that keeps the two separate.
---

A textbook published once is wrong a little more every year. This one is maintained, and this
page is the record.

## How it works

Every day, a scheduled job runs `scripts/radar.py`. It queries Europe PMC and OpenAlex for six
standing searches &mdash; the species, freeze tolerance, cryoprotectants, organ preservation,
biostasis, and preservation in spaceflight &mdash; discards anything already in
[the corpus](corpus.html) or already seen on a previous sweep, and scores what remains.

Scoring is deliberately simple and readable: points for naming the species, for naming one of
the three freeze-responsive genes, for the technique keywords that matter here, and extra
points for language suggesting a result contradicts something. It then checks each candidate
against the wording of every claim in the [evidence ledger](evidence.html) and records which
claims it appears to touch.

`scripts/propose.py` turns the day's findings into the entries below. Where an API key is
available it also asks a model for a short read on each finding that touches a claim &mdash;
which claim, and whether the paper would support it, contradict it, or fill a gap. Those reads
are labelled as automated and are not evidence of anything.

:::key
**The rule: the agent proposes, a person disposes.** Nothing on this page has been accepted
into the corpus. No claim regrades itself, no parameter updates itself, and no citation is
added without somebody opening the paper. An automated system that could quietly change what a
textbook asserts would be a worse thing than an out-of-date textbook.
:::

## What accepting a finding involves

When a maintainer decides a finding matters, the steps are the same every time, and they leave
a trail:

1. Read the paper. Not the abstract.
2. Add it to `data/literature.json` with an honest verification status &mdash; *Verified* only
   if the primary source was actually opened.
3. If it bears on a claim, edit `scripts/make_claims.py`, change the grade or the caution, and
   re-run it.
4. If it supplies a parameter, add it to `data/vl_inputs.json` and re-run `pytest tests` &mdash;
   the models must still reproduce everything else they were calibrated against.
5. Rebuild and commit. The commit is the audit trail.

That is five steps, deliberately. The friction is the feature: it is what stops a corpus from
drifting the way [chapter 16](ch16-field.html) describes.

## What would make a claim move

Three movements are expected, and one of them is uncomfortable.

**Unverified becoming supported** is the easiest and most overdue. The first independent
verification, on 28 November 2026, moved [#C14] [#C21] [#C24] this way and reworded each to its
primary source; [#C22] is still waiting for somebody to open a paper that already exists.

**Open becoming supported** is what the research programme is for. [#C23], the restart, is the
one to watch.

**Established becoming contested** is the uncomfortable one, and the reason the radar scores
contradiction language highly. A new measurement that disagrees with an old one should surface
here rather than being averaged quietly into the consensus.

## The log
