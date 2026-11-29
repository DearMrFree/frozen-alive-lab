"""Referential integrity of the corpus: every identifier the lab cites must exist.

A claim that points at a paper nobody can find, a programme that lists a study that was
renamed, or a funding fit for a study that no longer exists would each make the site quietly
wrong. These tests make them loud.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    with open(os.path.join(ROOT, "data", f"{name}.json"), encoding="utf-8") as f:
        return json.load(f)


def ids(name):
    return {it["id"] for it in load(name)["items"] if "id" in it}


ALL = set()
for _n in ("literature", "labs", "claims", "studies", "datasets", "federal_projects", "funding_programs",
           "space_track", "citizen_science", "vl_inputs", "programmes", "contacts"):
    try:
        ALL |= ids(_n)
    except FileNotFoundError:
        pass

GRADES = {"established", "supported", "contested", "unverified", "open"}


def test_claim_grades_and_refs():
    for c in load("claims")["items"]:
        assert c["grade"] in GRADES, c["id"]
        for r in c.get("refs", []):
            assert r in ALL, f"{c['id']} cites unknown {r}"
        if c["grade"] in ("established", "supported"):
            assert c.get("refs"), f"{c['id']} is {c['grade']} with no source"


def test_claim_history_records_previous_grade():
    for c in load("claims")["items"]:
        for h in c.get("history", []):
            assert h.get("date") and h.get("by"), c["id"]
            if "grade_before" in h:
                assert h["grade_before"] in GRADES and h["grade_before"] != c["grade"] or len(c["history"]) > 1


def test_programmes_point_at_real_things():
    claims, studies = ids("claims"), ids("studies")
    funds, dsets = ids("funding_programs"), ids("datasets")
    vl = ids("vl_inputs")
    chapters = {f[:-3] for d in ("chapters", "back", "front", "lab")
                for f in os.listdir(os.path.join(ROOT, "content", d)) if f.endswith(".md")}
    chapters |= {"index"}
    for p in load("programmes")["items"]:
        for c in p["claims"]:
            assert c in claims, (p["id"], c)
        for g in p["open"]:
            assert g in claims or g in vl, (p["id"], g)
        for s in p["studies"]:
            assert s in studies, (p["id"], s)
        for f in p["funding"]:
            assert f in funds, (p["id"], f)
        for d in p["datasets"]:
            assert d in dsets, (p["id"], d)
        for ch in p["chapters"]:
            assert ch in chapters, (p["id"], ch)


def test_every_study_has_a_programme_and_a_funding_fit():
    studies = ids("studies")
    in_prog = {s for p in load("programmes")["items"] for s in p["studies"]}
    fit = load("funding_fit")
    mech = {m["id"] for m in fit["mechanisms"]}
    fitted = {i["study"] for i in fit["items"]}
    assert studies == in_prog, studies ^ in_prog
    assert studies == fitted, studies ^ fitted
    for i in fit["items"]:
        assert set(i["mechanisms"]) <= mech


def test_chapter_claim_references_exist():
    claims = ids("claims")
    for d in ("chapters", "back", "front", "lab"):
        folder = os.path.join(ROOT, "content", d)
        for fn in os.listdir(folder):
            if fn.endswith(".md"):
                text = open(os.path.join(folder, fn), encoding="utf-8").read()
                for cid in re.findall(r"\[#(C\d+)\]", text):
                    assert cid in claims, f"{fn} cites unknown claim {cid}"


def test_no_survival_numbers_from_the_engine():
    """The project never outputs a survival or viability estimate (CLAUDE.md)."""
    e = load("engine_runs")
    for arm in e["items"]:
        assert not any(k for k in arm if "surviv" in k or "viab" in k), arm


def test_verification_checks_bear_on_real_ids():
    for a in load("verification")["items"]:
        for c in a["checks"]:
            for x in c["bears_on"]:
                assert x in ALL, x
