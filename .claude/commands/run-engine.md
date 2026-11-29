---
description: Re-run the Claude Science freezing engine and refresh its recorded outputs
argument-hint: [what to change, e.g. "use the Barratt 1998 liver Lp"]
---
Re-run the Stefan + Kedem-Katchalsky engine in `engines/claude_science/`. Change requested: $ARGUMENTS

1. Read `engines/claude_science/README.md` first: the engine is provisional, and its status
   section says why.
2. If a parameter is to change, edit it in `params_woodfrog.py` only, re-tag it (`[MEASURED V..]`
   with its source, or `[PROVISIONAL]`), and explain the change.
3. Run `python engines/claude_science/run_protocols.py` (about two minutes), then
   `python scripts/import_engine_runs.py`, the tests, and the build.
4. Report how the calibration metrics and the five protocol arms moved. Never report a survival
   or viability estimate.
