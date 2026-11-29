---
description: Re-run the live database checks (genome, federal awards, occurrence counts)
---
Run `python scripts/live_checks.py` and compare its output with the ledger.

1. If the network is blocked, say which hosts failed and stop.
2. Compare: the genome record against D01 and C35; NSF and NIH awards against
   `data/federal_projects.json` and C48/C57; GBIF and iNaturalist counts against D10, D11 and C50.
3. Propose updates (new award rows, refreshed counts in dataset rows and claim details) and an
   audit entry for `data/verification.json`. Wait for my confirmation before writing.
