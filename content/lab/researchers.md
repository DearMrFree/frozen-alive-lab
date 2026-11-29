---
title: For researchers
slug: researchers
kind: lab
layout: wide
kicker: Use it, check it, extend it
summary: Everything a researcher needs to cite the lab, download its data, run its models, reproduce its checks and contribute a paper, a correction or a challenge. The corpus is open; the rule for changing it is the same for everyone.
---

## Start here

| If you want to… | Go to |
|---|---|
| Know what is settled and what is open | the [evidence ledger](evidence.html) and the [research programmes](research.html) |
| Download the data | the open-data table below, or [`api/v1/index.json`](api/v1/index.json) |
| Run the models | the [virtual lab](lab.html) in your browser, or the repository locally |
| See how a claim got its grade | the [verification log](verification.html) |
| Find who works on what | the [field](people.html#field) and the [atlas](atlas.html) |
| Cite the lab | `CITATION.cff` in the repository, or the [BibTeX of the whole corpus](corpus.bib) |
| Propose something | the buttons below; every proposal is reviewed by a person |

## Contribute

The lab works the same way for outside researchers as for its own AI systems: you propose, the
editors read the source and decide, and the change is logged with what it replaced. A good
proposal names its primary source, with a DOI, and quotes the number at issue.

{{repo-links}}

Pull requests are welcome. The checklist in the repository's pull-request template is the bar:
tests pass, no grade changes without an entry in the amendments table, every correction has a
row in the errata, and no survival or viability numbers anywhere.

## Open data

{{datasets-index}}

From Python, without the website:

```python
from labcore import corpus

corpus.grade_counts()                 # how sure the lab is, overall
corpus.claims(grade="open")           # the research questions
corpus.sources("C14")                 # what a claim rests on
corpus.to_frame("literature")         # a pandas DataFrame
```

## Run the lab locally

```bash
git clone <repository> && cd frozen-alive-lab
pip install -e ".[server,engines,notebooks]"
make test          # parity, validation, corpus integrity, schemas
make serve         # http://127.0.0.1:8000 — the site, the models over REST, the database proxy
```

Or with Docker: `docker build -t frozen-alive-lab . && docker run -p 8000:8000 frozen-alive-lab`.
The repository also opens in GitHub Codespaces through its dev container.

The local server adds what a static website cannot: a proxy for databases that do not allow
browser requests (NCBI Datasets, NSF, NIH RePORTER and others), the models over REST, and the
Claude Science freezing engine at `POST /api/engines/stefan-kk`. Interactive API documentation
is at `/docs`.

## Notebooks

Four notebooks in `notebooks/` reproduce the lab's main analyses from the data files:

1. **A tour of the corpus**: grades by domain, the open questions, the sources behind a claim.
2. **The models**: the cell water-transport and whole-frog models against the measurements they were calibrated to.
3. **The Claude Science engine**: its calibration, the five protocol arms and one arm re-run live.
4. **Live databases**: the genome record, federal awards and occurrence counts, queried as the verification log describes.

## Working with Claude Code

The repository is set up for Claude Code. Run `claude` in it and the working agreement in
`CLAUDE.md` loads, with commands for the lab's recurring jobs: `/add-study`, `/verify-claim`,
`/triage-radar`, `/live-check`, `/new-correction`, `/run-engine` and `/build-site`. The
`verifier` agent grades claims without seeing the ledger's grades, so a check made with it is
independent by construction. None of the commands publishes anything.

## Data dictionary

The fields of the main tables. Every file in `data/` has a JSON schema in `schemas/`, and the
test suite validates the data against it on every build.

{{data-dictionary}}

## Licences and citation

Data and text are released under CC BY 4.0; code under the MIT licence. The findings
summarised here belong to the researchers who made them: cite the primary sources for findings,
and the lab for its corpus, grades, models and corrections.

To collaborate formally, propose a study, or discuss access to tissue or data, write to
Dr. Freedom Cheteni (freedom@thevrschool.org).
