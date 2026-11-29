# Frozen Alive Lab

**An AI-enabled research laboratory at research.university, and the living textbook it
maintains.** It studies the American wood frog (*Lithobates sylvaticus*, now *Boreorana
sylvatica*) and whether its freeze tolerance can help keep human organs alive on a shelf.

Live at **[space.research.university](https://space.research.university)** ·
[Textbook PDF](https://space.research.university/download/frozen-alive.pdf) ·
[Case for support PDF](https://space.research.university/download/case-for-support.pdf)

---

Each autumn the wood frog lets two-thirds of the water in its body turn to ice. Its heart stops,
it stays frozen for about two hundred days, and then it thaws and breeds. A donor liver lasts
about eight to ten hours in cold storage. This repository is a laboratory built around that gap:
research programmes, a graded evidence ledger, a textbook, simulators, a knowledge graph, a
verification log and a case for funders, all generated from the same data files.

## What is in here

| | |
|---|---|
| **6 research programmes** | biochemistry, biophysics, thaw and restart, translation, space, field ecology |
| **60 graded claims** | each marked established, supported, contested, unverified or open, with its history |
| **80 studies** | each with what was actually checked, not just what was cited |
| **46 published corrections** | most of them against the founders' own earlier materials |
| **12 fundable studies** | each closing a named gap, behind gates set in advance |
| **16-chapter textbook** | web and PDF, with instruments embedded in the chapters |
| **Virtual laboratory** | six browser instruments, a live console for 16 scientific and funding databases, and a server-side Stefan + Kedem–Katchalsky engine built in Claude Science |
| **Atlas** | an interactive graph of every link between programmes, claims, studies, papers, labs, chapters, datasets and funding |
| **Verification log** | every check against primary sources and live databases, and every change it made |

## How it stays honest

- **One source of truth.** Every page, PDF, figure and number comes from `data/`. Nothing is
  typed twice.
- **The agent proposes, a person disposes.** Four AI systems work here (Claude, Claude Science,
  the daily research radar and an independent verifier). None may mark a source verified,
  change a measured parameter or regrade a claim without the change being logged with what it
  replaced. See `CLAUDE.md`.
- **Checked, not asserted.** The first independent verification (28 Nov 2026) reworded ten
  claims, regraded fourteen and added ten, and confirmed the genome, the federal awards and the
  citizen-science counts by live query.
- **No survival numbers.** The models compute physical and chemical state, never survival.

## Quick start

```bash
pip install -e ".[server,engines,notebooks,dev]"   # or: make install
make test       # parity, validation, corpus integrity and schema checks (33 tests)
make serve      # builds, then http://127.0.0.1:8000 with the models and database proxy (API docs at /docs)
```

Or `docker build -t frozen-alive-lab . && docker run -p 8000:8000 frozen-alive-lab`, or open the
repository in GitHub Codespaces (it has a dev container).

## For researchers

- **Open data:** every table in `data/` as JSON and CSV with a JSON schema in `schemas/`; the
  built site serves an index at `/api/v1/index.json`. Data and text CC BY 4.0, code MIT.
- **From Python:** `from labcore import corpus; corpus.claims(grade="open")`.
- **Notebooks:** `notebooks/01`–`04` tour the corpus, run the models against their
  measurements, run the Claude Science engine and query the live databases.
- **Reproducible checks:** `python scripts/live_checks.py` re-runs the genome, federal-award and
  occurrence queries behind the live claims.
- **Contribute:** issue templates for proposing a paper, reporting a correction or challenging a
  grade; `CONTRIBUTING.md` and the pull-request checklist set the bar. Cite via `CITATION.cff`.

## Working in Claude Code

Run `claude` in the repository. `CLAUDE.md` loads as the working agreement, and the lab's jobs
are slash commands: `/add-study`, `/verify-claim`, `/triage-radar`, `/live-check`,
`/new-correction`, `/run-engine`, `/build-site`. The `verifier` agent grades claims without
seeing the ledger's grades. `.claude/settings.json` pre-approves tests and builds and nothing
that publishes.

PDFs (need Chrome or Chromium on `PATH`):

```bash
python scripts/build_pdf.py         # dist/frozen-alive.pdf, the textbook
python scripts/build_brief.py       # dist/case-for-support.pdf, two pages for funders
```

The optional server adds a database proxy (NCBI, NCBI Datasets, UniProt, AlphaFold, Europe PMC,
OpenAlex, Crossref, NSF, NIH RePORTER, GBIF, iNaturalist, NASA OSDR, PubChem, RCSB,
ClinicalTrials.gov), the models over REST, and the research engine:

```bash
pip install fastapi uvicorn
python -m uvicorn server.app:app --reload
# POST /api/engines/stefan-kk   one protocol arm through the Claude Science engine
```

## Deploying to GitHub Pages at space.research.university

1. Create a repository on GitHub (for example `frozen-alive-lab`) and push this folder to `main`.
2. In the repository, **Settings → Pages → Build and deployment → Source: GitHub Actions**.
   The `Build and deploy` workflow tests, builds, renders both PDFs and publishes.
3. At your DNS provider for `research.university`, add a record:
   `CNAME  space  →  <your-github-account>.github.io`
4. Back in **Settings → Pages**, set the custom domain to `space.research.university` (the build
   also writes `site/CNAME`) and tick **Enforce HTTPS** once the certificate is issued.
5. Optional: add `ANTHROPIC_API_KEY` under **Settings → Secrets → Actions** so the daily radar
   adds an automated read to each finding. It works without it.

The `Daily research radar` workflow runs at 06:12 UTC, commits each sweep and opens an issue
when something touches a claim.

## Layout

```
.claude/     Claude Code commands, agents and permissions
data/        the corpus — JSON, the single source of truth
schemas/     JSON schema for every data file (the data dictionary)
notebooks/   four reproducible notebooks
content/     lab/ (home, research, people, support, atlas, methods, verification, Claude Science)
             front/ chapters/ back/ (the textbook)  updates/ (radar log)
labcore/     browser-twin models in Python (parity-tested against site_src/assets/js/lab/)
engines/     heavier research engines; claude_science/ is the Stefan + KK freezing engine
scripts/     build, PDFs, brief, figures, claims, studies, radar, proposals, page checks
server/      optional FastAPI server: database proxy, models and engines over REST
site_src/    CSS, JS (book, lab instruments, atlas), fonts, KaTeX
tests/       parity, validation and corpus integrity
```

## Credits

Founded by Dr. Freedom Cheteni and Waqas "Qas" Nasir at Hacker Dojo, Santa Clara, in November
2026. Built with Claude and Claude Science.

The findings summarised here belong to the researchers who made them. Kenneth Storey, whose
laboratory produced most of what this lab can state plainly about this animal, died in 2025.
