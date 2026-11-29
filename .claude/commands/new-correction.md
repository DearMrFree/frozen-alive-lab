---
description: Publish a correction to the book or the earlier materials
argument-hint: <what was wrong>
---
Record a correction: $ARGUMENTS

Corrections are published, not applied silently (CLAUDE.md).

1. Find every place the wrong statement appears (`grep -rn` across `content/`, `data/`,
   `scripts/make_claims.py` and `engines/`).
2. Add a row to `data/errata.json` with the next `n` and `E` id: where, what it said, what the
   source says, the source, severity and the fix.
3. Fix each occurrence. If a claim's wording or grade changes, do it through the `AMEND` table.
4. Run the tests and rebuild, and list every file changed.
