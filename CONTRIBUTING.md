# Contributing to Frozen Alive Lab

Thank you. This lab is built to be checked, and outside eyes are the best check it has.

## The one rule

**The agent proposes. A person disposes.** That applies to people too: anyone may propose a
paper, a correction or a different grade; an editor who has read the source decides, and the
decision is logged with what it replaced. Read `CLAUDE.md` for the full working agreement.

## Ways to contribute

| You have… | Do this |
|---|---|
| A paper the corpus is missing | Open a **Propose a paper** issue with the DOI and what it measured |
| Found an error | Open a **Report a correction** issue with the primary source |
| A reason to regrade a claim | Open a **Challenge a claim** issue with the evidence |
| Code, a model or a fix | Open a pull request; the template's checklist is the bar |
| A collaboration in mind | Write to the founders (see the researchers page) |

## Setting up

```bash
pip install -e ".[server,engines,notebooks]"
make test
make build && make serve
```

If you use Claude Code, `claude` in the repository loads the working agreement and the lab's
commands (`/add-study`, `/verify-claim`, `/triage-radar`, `/live-check`, `/new-correction`,
`/run-engine`, `/build-site`).

## Standards

- Name who measured what, in which system, under which conditions. Never "studies show".
- Mark literature **Verified** only when you have read the primary text.
- Change a claim through the `AMEND` table in `scripts/make_claims.py`. The build records the
  previous grade and wording, and the verification page shows them.
- Publish corrections in `data/errata.json`; do not fix silently.
- Browser models exist twice (Python and JavaScript); the parity test must pass.
- No survival or viability numbers, ever.
- Plain prose, British-leaning spelling, no marketing language.

## Conduct

See `CODE_OF_CONDUCT.md`.
