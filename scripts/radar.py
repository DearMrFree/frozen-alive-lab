#!/usr/bin/env python3
"""radar.py — the daily literature sweep.

Searches public scientific APIs for work that bears on this corpus, discards anything already
known, scores what is left, and writes a dated findings file plus a human-readable proposal.

  python scripts/radar.py                 # sweep, write data/radar/YYYY-MM-DD.json
  python scripts/radar.py --since 14      # look back 14 days instead of the default 7
  python scripts/radar.py --dry-run       # print, write nothing

It never edits the corpus. Deciding what a new paper means for a claim is a judgement, and
the judgement belongs to a person. This script's job is to make sure the person is looking at
the right fifteen papers rather than the right fifteen hundred.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
RADAR = os.path.join(DATA, "radar")
UA = "frozen-alive-radar/1.0 (space.research.university; research corpus maintenance)"

# Queries, each tagged with the part of the book it feeds.
QUERIES = [
    ("animal", '"Rana sylvatica" OR "Lithobates sylvaticus" OR "Boreorana sylvatica"'),
    ("freeze-tolerance", '"freeze tolerance" AND (frog OR amphibian OR vertebrate)'),
    ("cryoprotectant", '"ice recrystallization inhibition" OR "antifreeze protein" AND cryopreservation'),
    ("organ-preservation", '"organ preservation" AND (supercooling OR "partial freezing" OR vitrification)'),
    ("biostasis", 'biostasis OR "synthetic torpor" OR "induced hibernation"'),
    ("space", '(hibernation OR torpor OR cryopreservation) AND (spaceflight OR microgravity)'),
]

GRADE_WORDS = {
    "contradicts": ["contrary", "contradict", "failed to replicate", "could not reproduce",
                    "unlike previous", "in contrast to earlier", "retract"],
    "confirms": ["confirm", "replicat", "consistent with", "corroborat"],
}


FUNDING_NSF = ['"wood frog"', '"Rana sylvatica"', '"freeze tolerance"', '"organ preservation"', 'vitrification organ', 'supercooling organ']
FUNDING_NIH = ['"wood frog" OR "Rana sylvatica" OR "Lithobates sylvaticus"', '"freeze tolerance" OR "freeze-tolerant"',
               '"organ banking" OR nanowarming OR isochoric OR "partial freezing" OR supercooling']


def funding_sweep(known_awards: set) -> dict:
    """Active NSF and NIH awards touching the lab's topics, flagged when not yet in the corpus.

    Proposes only: new awards are listed for a person to add to federal_projects.json.
    """
    out = {"nsf": [], "nih": [], "errors": []}
    today = dt.date.today()
    fields = "id,title,piFirstName,piLastName,awardeeName,expDate,fundsObligatedAmt"
    for q in FUNDING_NSF:
        url = ("https://api.nsf.gov/services/v1/awards.json?keyword=" + urllib.parse.quote(q)
               + "&expDateStart=" + today.strftime("%m/%d/%Y") + "&printFields=" + fields)
        try:
            for a in (fetch(url).get("response", {}).get("award") or []):
                if not re.search(r"cryo|preserv|vitrif|freez|frozen|hibernat|torpor|supercool|frog", a.get("title", ""), re.I):
                    continue
                out["nsf"].append({"award": a.get("id"), "title": a.get("title"), "pi": f'{a.get("piFirstName","")} {a.get("piLastName","")}'.strip(),
                                   "org": a.get("awardeeName"), "ends": a.get("expDate"), "amount": a.get("fundsObligatedAmt"),
                                   "new": str(a.get("id")) not in known_awards, "query": q})
        except Exception as e:  # noqa: BLE001
            out["errors"].append(f"nsf {q}: {e}")
        time.sleep(1.0)
    for q in FUNDING_NIH:
        body = {"criteria": {"advanced_text_search": {"operator": "advanced", "search_field": "projecttitle,terms,abstracttext",
                                                      "search_text": q}, "include_active_projects": True,
                             "project_end_date": {"from_date": today.isoformat(), "to_date": "2040-12-31"}},
                "include_fields": ["ProjectNum", "ProjectTitle", "PrincipalInvestigators", "Organization", "ProjectEndDate", "AwardAmount"],
                "limit": 50}
        try:
            req = urllib.request.Request("https://api.reporter.nih.gov/v2/projects/search", data=json.dumps(body).encode(),
                                         headers={"User-Agent": UA, "Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=60) as r:
                res = json.loads(r.read().decode("utf-8", "replace")).get("results", [])
            for p in res:
                num = p.get("project_num", "")
                out["nih"].append({"award": num, "title": p.get("project_title"),
                                   "pi": "; ".join(x.get("full_name", "") for x in p.get("principal_investigators") or []),
                                   "org": (p.get("organization") or {}).get("org_name"), "ends": (p.get("project_end_date") or "")[:10],
                                   "amount": p.get("award_amount"), "new": num not in known_awards, "query": q})
        except Exception as e:  # noqa: BLE001
            out["errors"].append(f"nih {q}: {e}")
        time.sleep(1.2)
    out["frog_awards"] = [a for a in out["nsf"] + out["nih"] if re.search(r"frog|sylvatic|freeze.toleran", a.get("title") or "", re.I)]
    return out


def fetch(url: str, timeout: int = 30):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def europepmc(query: str, since: str) -> list:
    q = f'({query}) AND (FIRST_PDATE:[{since} TO 3000-01-01])'
    url = ("https://www.ebi.ac.uk/europepmc/webservices/rest/search?query="
           + urllib.parse.quote(q) + "&format=json&pageSize=50&sort=P_PDATE_D%20desc")
    try:
        js = fetch(url)
    except Exception as e:  # noqa: BLE001
        return [{"_error": f"europepmc: {e}"}]
    out = []
    for r in js.get("resultList", {}).get("result", []):
        out.append({
            "source": "europepmc",
            "title": r.get("title", "").strip().rstrip("."),
            "authors": r.get("authorString", ""),
            "venue": r.get("journalTitle", "") or r.get("bookOrReportDetails", {}).get("publisher", ""),
            "year": r.get("pubYear"),
            "date": r.get("firstPublicationDate", ""),
            "doi": (r.get("doi") or "").lower(),
            "pmid": r.get("pmid", ""),
            "abstract": (r.get("abstractText") or "")[:1200],
            "url": f'https://doi.org/{r["doi"]}' if r.get("doi") else
                   (f'https://europepmc.org/article/{r.get("source","MED")}/{r.get("id","")}'),
        })
    return out


def openalex(query: str, since: str) -> list:
    url = ("https://api.openalex.org/works?search=" + urllib.parse.quote(query)
           + f"&filter=from_publication_date:{since}&per-page=40&sort=publication_date:desc"
           + "&mailto=corpus@research.university")
    try:
        js = fetch(url)
    except Exception as e:  # noqa: BLE001
        return [{"_error": f"openalex: {e}"}]
    out = []
    for r in js.get("results", []):
        doi = (r.get("doi") or "").replace("https://doi.org/", "").lower()
        inv = r.get("abstract_inverted_index") or {}
        abstract = ""
        if inv:
            words = sorted(((p, w) for w, ps in inv.items() for p in ps))
            abstract = " ".join(w for _, w in words)[:1200]
        out.append({
            "source": "openalex",
            "title": (r.get("title") or "").strip().rstrip("."),
            "authors": ", ".join(a["author"]["display_name"] for a in (r.get("authorships") or [])[:6]),
            "venue": ((r.get("primary_location") or {}).get("source") or {}).get("display_name", ""),
            "year": r.get("publication_year"),
            "date": r.get("publication_date", ""),
            "doi": doi,
            "pmid": "",
            "abstract": abstract,
            "url": r.get("doi") or (r.get("primary_location") or {}).get("landing_page_url", ""),
        })
    return out


def load_corpus():
    lit = json.load(open(os.path.join(DATA, "literature.json")))["items"]
    claims = json.load(open(os.path.join(DATA, "claims.json")))["items"]
    known_doi = set()
    known_title = set()
    for p in lit:
        link = (p.get("link") or "").lower()
        m = re.search(r"doi\.org/(.+)$", link)
        if m:
            known_doi.add(m.group(1).rstrip("/"))
        known_title.add(normalise(p.get("title", "")))
    return lit, claims, known_doi, known_title


def normalise(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def seen_before(item, known_doi, known_title, prior_dois, prior_titles) -> bool:
    d = item.get("doi", "")
    if d and (d in known_doi or d in prior_dois):
        return True
    t = normalise(item.get("title", ""))
    return bool(t) and (t in known_title or t in prior_titles)


def score(item, claims):
    """Rank a candidate and guess which claims it touches."""
    text = normalise(item.get("title", "") + " " + item.get("abstract", ""))
    pts = 0
    reasons = []
    if ("rana sylvatica" in text or "lithobates sylvaticus" in text or "boreorana sylvatica" in text
            or "wood frog" in text):
        pts += 10
        reasons.append("names the species")
    for term, w, why in [
        ("freeze tolerance", 5, "freeze tolerance"), ("cryoprotect", 4, "cryoprotectants"),
        ("recrystallization", 4, "ice recrystallisation"), ("recrystallisation", 4, "ice recrystallisation"),
        ("supercool", 4, "supercooling"), ("vitrification", 3, "vitrification"),
        ("partial freezing", 5, "partial freezing"), ("isochoric", 4, "isochoric"),
        ("organ preservation", 4, "organ preservation"), ("torpor", 3, "torpor"),
        ("hibernation", 2, "hibernation"), ("biostasis", 4, "biostasis"),
        ("fr10", 8, "fr10"), ("li16", 8, "li16"), ("fr47", 8, "fr47"),
        ("ice nucleat", 4, "ice nucleation"), ("transplant", 2, "transplantation"),
    ]:
        if term in text:
            pts += w
            reasons.append(why)
    signal = None
    for kind, words in GRADE_WORDS.items():
        if any(w in text for w in words):
            signal = kind
            pts += 3 if kind == "contradicts" else 1
    touches = []
    for c in claims:
        key = normalise(c["claim"])[:60]
        overlap = len(set(key.split()) & set(text.split()))
        if overlap >= 5:
            touches.append(c["id"])
    return pts, sorted(set(reasons)), signal, touches[:6]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", type=int, default=7, help="days to look back")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--min-score", type=int, default=6)
    ap.add_argument("--no-funding", action="store_true", help="skip the NSF and NIH award sweep")
    args = ap.parse_args()

    since = (dt.date.today() - dt.timedelta(days=args.since)).isoformat()
    lit, claims, known_doi, known_title = load_corpus()

    os.makedirs(RADAR, exist_ok=True)
    prior_dois, prior_titles = set(), set()
    for fn in os.listdir(RADAR):
        if fn.endswith(".json"):
            try:
                prev = json.load(open(os.path.join(RADAR, fn)))
            except ValueError:
                continue
            for it in prev.get("findings", []):
                if it.get("doi"):
                    prior_dois.add(it["doi"])
                prior_titles.add(normalise(it.get("title", "")))

    raw, errors = [], []
    for tag, q in QUERIES:
        for fn in (europepmc, openalex):
            res = fn(q, since)
            for r in res:
                if "_error" in r:
                    errors.append(r["_error"])
                    continue
                r["query"] = tag
                raw.append(r)
            time.sleep(1.0)

    by_key, findings = {}, []
    for it in raw:
        key = it.get("doi") or normalise(it.get("title", ""))
        if not key or key in by_key:
            if key in by_key and it.get("abstract") and not by_key[key].get("abstract"):
                by_key[key]["abstract"] = it["abstract"]
            continue
        by_key[key] = it
    for it in by_key.values():
        if seen_before(it, known_doi, known_title, prior_dois, prior_titles):
            continue
        pts, reasons, signal, touches = score(it, claims)
        if pts < args.min_score:
            continue
        it["score"] = pts
        it["reasons"] = reasons
        it["signal"] = signal
        it["touches_claims"] = touches
        it.pop("abstract_full", None)
        findings.append(it)
    findings.sort(key=lambda x: (-x["score"], x.get("date", "")))

    known_awards = set()
    try:
        for f in json.load(open(os.path.join(DATA, "federal_projects.json")))["items"]:
            for a in re.split(r"[;,\s]+", str(f.get("award", ""))):
                if a:
                    known_awards.add(a)
    except (OSError, ValueError):
        pass
    funding = funding_sweep(known_awards) if not getattr(args, "no_funding", False) else {}

    today = dt.date.today().isoformat()
    payload = {
        "date": today, "since": since, "queries": [q for _, q in QUERIES], "funding": funding,
        "scanned": len(by_key), "kept": len(findings), "errors": errors,
        "findings": findings[:40],
        "note": ("Candidates only. Nothing here has been read, verified or accepted into the "
                 "corpus. A human decides what, if anything, changes."),
    }

    if args.dry_run:
        print(json.dumps(payload, indent=1)[:6000])
        return

    out = os.path.join(RADAR, f"{today}.json")
    json.dump(payload, open(out, "w"), ensure_ascii=False, indent=1)
    print(f"radar {today}: scanned {len(by_key)}, kept {len(findings)} -> {out}")
    if errors:
        print("errors:", "; ".join(dict.fromkeys(errors)))
    if funding:
        new = [a for a in funding.get("nsf", []) + funding.get("nih", []) if a.get("new")]
        print(f"funding: {len(funding.get('nsf', []))} NSF, {len(funding.get('nih', []))} NIH active; "
              f"{len(new)} not yet in the corpus; {len(funding.get('frog_awards', []))} name the frog or freeze tolerance")
    for f in findings[:10]:
        tc = (" touches " + ",".join(f["touches_claims"])) if f["touches_claims"] else ""
        print(f'  [{f["score"]:>3}] {f.get("date","")} {f["title"][:90]}{tc}')


if __name__ == "__main__":
    sys.exit(main())
