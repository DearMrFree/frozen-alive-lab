#!/usr/bin/env python3
"""propose.py — turn a radar sweep into a human-readable proposal.

  python scripts/propose.py                    # latest sweep
  python scripts/propose.py --date 2026-11-28
  python scripts/propose.py --github           # also write a GitHub issue body

Reads the day's findings, groups them by the part of the corpus they touch, and writes
content/updates/YYYY-MM-DD.md: a short note a maintainer can read in two minutes and act on.

If ANTHROPIC_API_KEY is set, each finding is also sent to Claude with the claim it appears to
touch, and the model's short assessment is included. Without the key the script still works;
the proposal is then purely mechanical. Either way the output is a *proposal*. No claim is
regraded and no data file is edited by this script.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import textwrap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
RADAR = os.path.join(DATA, "radar")
UPDATES = os.path.join(ROOT, "content", "updates")

MODEL = os.environ.get("FA_MODEL", "claude-sonnet-4-6")

ASSESS_PROMPT = """You maintain a research corpus on wood frog freeze tolerance and organ preservation.

A literature sweep found this paper:

Title: {title}
Authors: {authors}
Venue: {venue} ({year})
Abstract: {abstract}

It may bear on these claims already in the corpus:
{claims}

In at most 60 words, say which claim it touches and whether it would (a) support it,
(b) contradict it, (c) fill a gap, or (d) is not actually relevant. Be willing to say (d);
most papers are not relevant. Do not speculate beyond the abstract. If the abstract does not
contain enough to judge, say so."""


def latest_radar():
    files = sorted(f for f in os.listdir(RADAR) if f.endswith(".json"))
    return files[-1][:-5] if files else None


def assess(finding, claims_by_id):
    """Ask Claude for a one-line read on a finding. Returns None if unavailable."""
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        return None
    try:
        import anthropic  # type: ignore
    except ImportError:
        return None
    touched = [claims_by_id[c] for c in finding.get("touches_claims", []) if c in claims_by_id]
    if not touched:
        return None
    claims_txt = "\n".join(f'- {c["id"]} [{c["grade"]}] {c["claim"]}' for c in touched)
    prompt = ASSESS_PROMPT.format(
        title=finding.get("title", ""), authors=finding.get("authors", "")[:200],
        venue=finding.get("venue", ""), year=finding.get("year", ""),
        abstract=(finding.get("abstract") or "")[:1500], claims=claims_txt)
    try:
        client = anthropic.Anthropic(api_key=key)
        msg = client.messages.create(model=MODEL, max_tokens=200,
                                     messages=[{"role": "user", "content": prompt}])
        return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text").strip()
    except Exception as e:  # noqa: BLE001
        return f"(assessment unavailable: {e})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--github", action="store_true")
    ap.add_argument("--max-assess", type=int, default=8)
    args = ap.parse_args()

    date = args.date or latest_radar()
    if not date:
        print("no radar sweeps found; run scripts/radar.py first")
        return 1
    sweep = json.load(open(os.path.join(RADAR, f"{date}.json")))
    claims = json.load(open(os.path.join(DATA, "claims.json")))["items"]
    by_id = {c["id"]: c for c in claims}

    findings = sweep.get("findings", [])
    assessed = 0
    for f in findings:
        if assessed >= args.max_assess:
            break
        if f.get("touches_claims"):
            note = assess(f, by_id)
            if note:
                f["assessment"] = note
                assessed += 1

    os.makedirs(UPDATES, exist_ok=True)
    lines = [f"## {date}", ""]
    if not findings:
        lines += [f'Swept {sweep.get("scanned", 0)} records since {sweep.get("since", "")}. '
                  "Nothing new that bears on the corpus.", ""]
    else:
        lines += [f'Swept {sweep.get("scanned", 0)} records since {sweep.get("since", "")}; '
                  f"{len(findings)} worth a look. None of this has been read or accepted &mdash; "
                  "these are candidates for a human to judge.", ""]
        touching = [f for f in findings if f.get("touches_claims")]
        other = [f for f in findings if not f.get("touches_claims")]
        if touching:
            lines += ["**Bearing on existing claims**", ""]
            for f in touching:
                cl = ", ".join(f["touches_claims"])
                lines.append(f'- **{f["title"]}** &mdash; {f.get("venue","")} '
                             f'{f.get("year","")}. Touches {cl}. '
                             f'[source]({f.get("url","")})')
                if f.get("assessment"):
                    lines.append(f'  <br><span class="muted">Automated read: '
                                 f'{f["assessment"]}</span>')
            lines.append("")
        if other:
            lines += ["**Possibly relevant, no claim matched**", ""]
            for f in other[:15]:
                lines.append(f'- {f["title"]} &mdash; {f.get("venue","")} {f.get("year","")}. '
                             f'[source]({f.get("url","")})')
            lines.append("")
    if sweep.get("errors"):
        lines += ["*Sweep errors: " + "; ".join(dict.fromkeys(sweep["errors"]))[:300] + "*", ""]

    out = os.path.join(UPDATES, f"{date}.md")
    open(out, "w", encoding="utf-8").write("\n".join(lines))
    print(f"wrote {out} ({len(findings)} findings, {assessed} assessed)")

    if args.github:
        body = ["A literature sweep found candidates for the corpus. Nothing has been accepted.", ""]
        body += lines[2:]
        body += ["", "---", "", "To accept one:",
                 "1. Read the paper.",
                 "2. Add it to `data/literature.json` with an honest verification status.",
                 "3. If it changes a claim, edit `scripts/make_claims.py` and re-run it.",
                 "4. If it changes a parameter, edit `data/vl_inputs.json` and re-run the tests.",
                 "5. `python scripts/build.py` and commit."]
        open(os.path.join(ROOT, "radar-issue.md"), "w", encoding="utf-8").write("\n".join(body))
        print("wrote radar-issue.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
