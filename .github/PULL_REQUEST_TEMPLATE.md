## What this changes

## Checklist

- [ ] `python -m pytest tests -q` passes
- [ ] Every new or changed number traces to a primary source, or is labelled an assumption
- [ ] Literature marked **Verified** only where the primary text was read
- [ ] Grade or wording changes go through the `AMEND` table in `scripts/make_claims.py`, never by editing an original claim
- [ ] Each correction has a row in `data/errata.json`
- [ ] Browser models changed in both `labcore/` and `site_src/assets/js/lab/models.js`
- [ ] No survival or viability estimates anywhere
- [ ] `python scripts/build.py` runs with 0 build errors
