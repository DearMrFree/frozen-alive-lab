#!/usr/bin/env python3
"""Re-run the live database checks behind the ledger's live claims.

  python scripts/live_checks.py             # writes data/live_checks/YYYY-MM-DD.json
  python scripts/live_checks.py --dry-run   # prints, writes nothing

Reproduces the checks of the 28 November 2026 verification: the wood frog genome record
(NCBI Datasets), active federal awards (NSF Award API, NIH RePORTER), and occurrence counts
(GBIF, iNaturalist). It proposes; it never edits the ledger. Compare its output with
claims C35, C48, C50 and C57 and with datasets D01, D10 and D11.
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
OUT = os.path.join(ROOT, "data", "live_checks")
UA = "frozen-alive-live-checks/1.0 (space.research.university)"
TAXID = 45438
GBIF_KEY = 2427072
INAT_TAXON = 66012


def get(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def post(url, body, timeout=60):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"User-Agent": UA, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def check(name, fn, results, errors):
    try:
        results[name] = fn()
    except Exception as e:  # noqa: BLE001
        errors.append(f"{name}: {e}")
    time.sleep(1.0)


def genome():
    j = get(f"https://api.ncbi.nlm.nih.gov/datasets/v2/genome/taxon/{TAXID}/dataset_report")
    out = []
    for r in j.get("reports", []):
        ai, st = r.get("assembly_info", {}), r.get("assembly_stats", {})
        out.append({"accession": r.get("accession"), "name": ai.get("assembly_name"),
                    "level": ai.get("assembly_level"), "released": ai.get("release_date"),
                    "submitter": ai.get("submitter"), "bioproject": ai.get("bioproject_accession"),
                    "total_length": st.get("total_sequence_length"), "scaffold_n50": st.get("scaffold_n50"),
                    "annotated": bool(r.get("annotation_info"))})
    return out


NSF_QUERIES = ['"wood frog"', '"Rana sylvatica"', '"Lithobates sylvaticus"', '"freeze tolerance"',
               '"freeze tolerant"', '"organ preservation"', 'cryopreservation organ', 'supercooling organ']
RELEVANT = re.compile(r"cryo|preserv|vitrif|freez|frozen|hibernat|torpor|supercool|frog|sylvatic", re.I)


def nsf():
    today = dt.date.today().strftime("%m/%d/%Y")
    fields = "id,title,piFirstName,piLastName,awardeeName,expDate,fundsObligatedAmt"
    hits, frog = {}, []
    for q in NSF_QUERIES:
        url = ("https://api.nsf.gov/services/v1/awards.json?keyword=" + urllib.parse.quote(q)
               + f"&expDateStart={today}&printFields={fields}")
        for a in (get(url).get("response", {}).get("award") or []):
            if RELEVANT.search(a.get("title", "")):
                hits[a["id"]] = {"award": a["id"], "title": a.get("title"), "ends": a.get("expDate"),
                                 "pi": f'{a.get("piFirstName", "")} {a.get("piLastName", "")}'.strip(),
                                 "org": a.get("awardeeName"), "obligated": a.get("fundsObligatedAmt")}
        time.sleep(1.0)
    for a in hits.values():
        if re.search(r"frog|sylvatic|freeze.toleran", a["title"] or "", re.I):
            frog.append(a)
    atp = get("https://api.nsf.gov/services/v1/awards/1941543.json?printFields=id,startDate,expDate,fundsObligatedAmt")
    return {"active_relevant": sorted(hits.values(), key=lambda x: x["award"]), "naming_frog_or_freeze_tolerance": frog,
            "atp_bio": (atp.get("response", {}).get("award") or [{}])[0]}


NIH_QUERIES = ['"wood frog" OR "Rana sylvatica" OR "Lithobates sylvaticus"', '"freeze tolerance" OR "freeze-tolerant"',
               '"organ banking" OR nanowarming OR isochoric OR "partial freezing" OR "organ preservation" AND (subzero OR supercool OR vitrification)']


def nih():
    out = {}
    for q in NIH_QUERIES:
        body = {"criteria": {"advanced_text_search": {"operator": "advanced", "search_field": "projecttitle,terms,abstracttext",
                                                      "search_text": q}, "include_active_projects": True, "exclude_subprojects": True,
                             "project_end_date": {"from_date": dt.date.today().isoformat(), "to_date": "2040-12-31"}},
                "include_fields": ["ProjectNum", "ProjectTitle", "PrincipalInvestigators", "Organization",
                                   "ProjectEndDate", "AwardAmount", "FiscalYear"], "limit": 50}
        j = post("https://api.reporter.nih.gov/v2/projects/search", body)
        out[q] = {"total": (j.get("meta") or {}).get("total"),
                  "projects": [{"award": p.get("project_num"), "title": p.get("project_title"),
                                "pi": "; ".join(x.get("full_name", "") for x in p.get("principal_investigators") or []),
                                "org": (p.get("organization") or {}).get("org_name"),
                                "ends": (p.get("project_end_date") or "")[:10], "amount": p.get("award_amount")}
                               for p in j.get("results", [])]}
        time.sleep(1.2)
    return out


def gbif():
    tot = get(f"https://api.gbif.org/v1/occurrence/search?taxonKey={GBIF_KEY}&limit=0")["count"]
    hum = get(f"https://api.gbif.org/v1/occurrence/search?taxonKey={GBIF_KEY}&limit=0&basisOfRecord=HUMAN_OBSERVATION")["count"]
    spe = get(f"https://api.gbif.org/v1/occurrence/search?taxonKey={GBIF_KEY}&limit=0&basisOfRecord=PRESERVED_SPECIMEN")["count"]
    return {"species_key": GBIF_KEY, "occurrences": tot, "human_observations": hum, "preserved_specimens": spe}


def inat():
    obs = get(f"https://api.inaturalist.org/v1/observations?taxon_id={INAT_TAXON}&per_page=0")["total_results"]
    rg = get(f"https://api.inaturalist.org/v1/observations?taxon_id={INAT_TAXON}&quality_grade=research&per_page=0")["total_results"]
    who = get(f"https://api.inaturalist.org/v1/observations/observers?taxon_id={INAT_TAXON}&per_page=1")["total_results"]
    return {"taxon_id": INAT_TAXON, "observations": obs, "research_grade": rg, "observers": who}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    results, errors = {}, []
    for name, fn in (("ncbi_genome", genome), ("nsf", nsf), ("nih_reporter", nih), ("gbif", gbif), ("inaturalist", inat)):
        check(name, fn, results, errors)
    payload = {"date": dt.date.today().isoformat(), "results": results, "errors": errors,
               "note": "Live query results. Proposals only: compare with C35, C48, C50, C57, D01, D10, D11 before changing anything."}
    if args.dry_run:
        print(json.dumps(payload, indent=1)[:8000])
        return 0
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"{payload['date']}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    print(f"live checks -> {path}; {len(results)} succeeded, {len(errors)} failed")
    for e in errors:
        print("  failed:", e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
