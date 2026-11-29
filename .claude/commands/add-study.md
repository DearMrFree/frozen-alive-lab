---
description: Read a paper and add it to the corpus with an honest verification status
argument-hint: <DOI, URL or citation>
---
Add this study to the Frozen Alive corpus: $ARGUMENTS

Follow CLAUDE.md, section "Adding a study to the corpus". In order:

1. Find and read the primary source. Use WebFetch on the DOI or publisher page; if only the
   abstract is reachable, say so and set the status to "Partly verified", never "Verified".
2. Check `data/literature.json` for a duplicate (same DOI or same first author and year).
3. Add the entry with the next free `P` id: short name, full title, venue, DOI link, labs
   (match `data/labs.json` ids), chapters, year, and a `finding` that states what was measured,
   in what system and under what conditions, with numbers and units as the paper gives them.
4. If it bears on an existing claim, propose the change as an entry in the `AMEND` table of
   `scripts/make_claims.py` (never edit the original entry) and show me the before and after.
   Do not change a grade until I confirm.
5. If it supplies a measured parameter, propose a `data/vl_inputs.json` row with units and the
   system it was measured in.
6. Run `python -m pytest tests -q` and `python scripts/build.py --quiet`, then report what changed.
