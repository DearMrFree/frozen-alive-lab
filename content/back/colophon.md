---
title: Colophon and how to run this
slug: colophon
kind: back
kicker: Back matter
summary: How the book is built, what it is made of, how to deploy it, and the terms it comes under.
---

## How this is built

Everything on this site is generated from plain files in one repository. There is no database,
no content management system and no build-time network access.

```
data/        the corpus, as JSON — the single source of truth
labcore/     the models, in Python
content/     the book, in markdown
site_src/    CSS, JavaScript, fonts
scripts/     build, figures, calibration, radar
server/      optional FastAPI server
tests/       parity and validation
```

`scripts/build.py` reads the markdown, expands the custom directives (`[@P19]` for a citation,
`[#C01]` for a claim, `{{table: literature}}` for a data table, `{{lab: cell}}` for an
instrument, `{{figure: cooling_rate}}` for a generated figure), renders the figures from the
models, and writes `site/`. `scripts/build_pdf.py` prints the same content through headless
Chrome, scanning the first pass for page numbers and re-rendering the contents with them.

## Typography and colour

Text is set in **Source Serif 4**, chosen for a large x-height that survives both screen
reading and a 170 × 244 mm print page. Interface elements, captions and tables use **Inter**.
Code and identifiers use **JetBrains Mono**. Mathematics is rendered by **KaTeX**. All four are
self-hosted; nothing is fetched from a font CDN.

Light and dark are both first-class. Figures are drawn as SVG with transparent backgrounds and
inverted in dark mode, so they carry no white rectangle into a dark page.

## Reproducing everything

```bash
git clone <this repository>
cd frozen-alive
pip install -r requirements.txt

python -m pytest tests            # parity between Python and JavaScript, plus validation
python scripts/calibrate_frog.py  # refit the whole-frog model from the published data
python scripts/build.py --pdf     # site/ and dist/frozen-alive.pdf
python -m http.server -d site 8000
```

Every figure in this book is produced by `scripts/figures.py` from the models and the data
files. Nothing is drawn by hand, and nothing is traced from another publication. If you change
a parameter in `data/vl_inputs.json` and rebuild, the figures change.

## Deploying it

The site is static, so anything that serves files will do. The repository is set up for GitHub
Pages with a custom domain:

1. Push to `main`. `.github/workflows/deploy.yml` runs the tests, builds the site and the PDF,
   and deploys to Pages.
2. In the repository settings, set Pages to deploy from GitHub Actions.
3. The build writes `site/CNAME` containing `space.research.university`, which is what tells
   Pages the custom domain.
4. At the DNS provider for `research.university`, add a `CNAME` record for the `space`
   subdomain pointing at `<account>.github.io`. Then enable **Enforce HTTPS** in the Pages
   settings once the certificate has been issued, which usually takes a few minutes and
   occasionally an hour.

A second workflow, `.github/workflows/radar.yml`, runs the literature sweep daily, commits the
findings, and opens an issue when something touches a claim in the
[evidence ledger](evidence.html). It needs no secrets to run; with an `ANTHROPIC_API_KEY`
secret it also adds a short automated read on each finding.

## Running the lab with a server

Most of the lab needs nothing but a static file server. The database console is the exception:
several public APIs do not send permissive cross-origin headers, and a browser cannot override
that. The included server proxies exactly those endpoints and nothing else:

```bash
pip install fastapi uvicorn
python -m uvicorn server.app:app --reload
```

It also exposes the models at `/api/sim/cell`, `/api/sim/frog` and `/api/sim/colligative`, and
the corpus at `/api/corpus/{name}`, so the same numbers are available to a script as to the
browser.

## What this book is made of

{{counts}}

## Credits and terms

Written by Dr. Freedom Cheteni and Waqas &ldquo;Qas&rdquo; Nasir, at research.university.

The research corpus, the models and the prose in this book are the authors' work and may be
reused with attribution. The findings summarised here belong to the researchers who made them;
each is cited, and the [bibliography](bibliography.html) records how thoroughly each was
checked. Nothing in this book reproduces substantial text from any source.

This book owes its existence to the researchers who spent careers on an animal most people
step over. Kenneth Storey and Janet Storey at Carleton, Jon Costanzo and Richard Lee at Miami,
Don Larson and Brian Barnes in Alaska, and the laboratories that have carried the work into
medicine. Kenneth Storey died in 2025. Much of what this book can state plainly, it can
state because of work from his laboratory.

:::note
**Not medical advice, and not a protocol.** This is a research textbook. Nothing in it is
clinical guidance, and the research programme in [chapter 15](ch15-programme.html) describes
studies at the level of questions and approvals rather than bench procedure, because the
protocol of record for any study is its approved institutional document, not a book.
:::

## Corrections

If something here is wrong, it should end up in the [corrections table](corpus.html#corrections)
with a fix attached. That table already has thirty-eight entries, most of them against the
authors' own earlier materials. Adding to it is the most useful thing a reader can do.
