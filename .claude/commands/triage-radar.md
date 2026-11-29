---
description: Read the latest research-radar sweep and propose what, if anything, enters the corpus
argument-hint: [YYYY-MM-DD]
---
Triage the research radar sweep for: $ARGUMENTS (if no date is given, the most recent file in `data/radar/`).

1. Read the sweep in `data/radar/`. Summarise the findings that score highest or touch a claim,
   and the funding section (new NSF or NIH awards not yet in `data/federal_projects.json`, and
   any award that names the wood frog or freeze tolerance).
2. For each finding worth reading, fetch the abstract or paper and say in one line whether it
   should enter the corpus, and why.
3. Propose, but do not write: literature rows, claim amendments, federal-project rows. Wait for
   my decision, then use /add-study for each paper I approve.
