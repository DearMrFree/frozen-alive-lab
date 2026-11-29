---
description: Independently re-check one or more claims against primary sources
argument-hint: <claim id(s), e.g. C14 C21>
---
Verify these claims independently: $ARGUMENTS

1. Delegate to the `verifier` subagent, giving it only the claim text and domain from
   `data/claims.json` (not the grade, detail or caution), and ask for its own grade, the best
   primary sources with DOIs, and the exact numbers as reported.
2. Compare its grade with the ledger's. For each disagreement, open the primary source
   yourself and decide which is right; say so explicitly, including when the verifier is wrong.
3. Propose amendments for the `AMEND` table in `scripts/make_claims.py`, new `data/literature.json`
   rows, and `data/errata.json` rows for any wording the book used that the source does not
   support. Show me the proposal and wait for my confirmation before writing.
4. After I confirm: apply, run `python scripts/make_claims.py`, append an audit to
   `data/verification.json` (who, scope, method, outcome, live checks, not done), run the tests
   and rebuild.
