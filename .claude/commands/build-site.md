---
description: Test, build the site and both PDFs, and check every page
---
1. `python -m pytest tests -q` — stop and report if anything fails.
2. `python scripts/build.py`
3. `python scripts/build_pdf.py` and `python scripts/build_brief.py` (need Chrome on PATH; skip
   with a note if it is missing).
4. `python scripts/check_pages.py --all` and report any page with console errors. The 404 for
   `api/health` on pages with the database console is the expected probe for the optional
   local server, not a fault.
