#!/usr/bin/env python3
"""Write schemas/*.schema.json — the data dictionary for every file in data/.

Field types and required keys are inferred from the data, then the descriptions and allowed
values below are laid on top. tests/test_schemas.py validates every data file against its
schema, so a malformed row fails the build. Re-run after adding a field:

  python scripts/make_schemas.py
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "schemas")

GRADES = ["established", "supported", "contested", "unverified", "open"]

DESCRIBE = {
    "claims": ("The evidence ledger: every substantive claim the lab makes, graded.", {
        "id": "Claim identifier, C01 onwards. Cited in text as [#C01].",
        "domain": "Topic group (Ecology and limits, Physics of freezing, Cryoprotectants, ...).",
        "grade": "established · supported · contested · unverified · open (see the methods page).",
        "claim": "The claim, worded no more strongly than its sources allow.",
        "detail": "The numbers and conditions behind the claim, as the sources report them.",
        "refs": "Identifiers of the sources: P (literature), D (datasets), F (federal projects), L (labs), S (space), CS (citizen science).",
        "chapter": "Textbook chapter number that teaches the claim.",
        "caution": "What a reader must know before repeating the claim.",
        "history": "Every amendment: date, who, and the grade or wording it replaced.",
    }),
    "literature": ("Every study in the corpus, with what was actually checked.", {
        "id": "Study identifier, P01 onwards. Cited in text as [@P01].",
        "short": "Short citation, e.g. 'Larson (2014)'.",
        "title": "Full title (marked 'to be confirmed' where only an abstract was seen).",
        "venue": "Journal, volume and pages, or preprint server.",
        "link": "DOI or stable URL.",
        "labs": "Producing laboratories, as L identifiers.",
        "chapters": "Textbook chapters that cite it.",
        "finding": "What it found, with system, conditions and numbers.",
        "verified": "Verified (primary text read) · Partly verified · Not re-checked · Standard reference.",
        "note": "Anything a reader should know about the source or its use here.",
        "year": "Publication year.",
    }),
    "studies": ("The research programme: studies the lab proposes, each closing a named gap.", {
        "id": "Study identifier, ST01 onwards.", "phase": "0 computational or field · 1 frog tissue and cells · 2 inbred mice · 3 human tissue or spaceflight.",
        "title": "Study title.", "question": "The research question.", "gap": "Claim (C), parameter (V) or gate the study closes.",
        "why": "Why it matters.", "approach": "The approach, at the level of design rather than bench procedure.",
        "readouts": "What would be measured.", "comparator": "The control or comparison.", "approvals": "Approvals required before it starts.",
        "cost": "$ under $25,000 · $$ $25,000–250,000 · $$$ over $250,000.", "duration": "Expected duration.",
        "widget": "Lab instrument that models it, if any.", "refs": "Supporting sources.", "partners": "Laboratories whose work it builds on (L identifiers).",
    }),
    "programmes": ("The six research programmes.", {
        "id": "RP1–RP6.", "title": "Programme title.", "short": "One-line description.", "question": "The programme's question.",
        "why": "Why it matters.", "claims": "Claims it rests on.", "open": "Open claims and missing parameters it exists to resolve.",
        "studies": "Studies in the programme.", "chapters": "Textbook pages (slugs).", "instruments": "Virtual-lab instruments.",
        "funding": "Funding programmes (FP identifiers).", "datasets": "Datasets (D identifiers).",
    }),
    "errata": ("Published corrections, mostly to the founders' earlier materials and to this book.", {
        "id": "E01 onwards.", "n": "Sequence number.", "where": "Where the error appeared.", "says": "What it said.",
        "source_says": "What the source actually says.", "source": "The source.", "severity": "High · Medium · Low.", "fix": "The fix applied.",
    }),
    "verification": ("Every verification pass over the ledger.", {
        "id": "A01 onwards.", "date": "Date of the pass.", "title": "Title.", "who": "Who or what checked.", "scope": "What was in scope.",
        "method": "How.", "outcome": "What changed.", "checks": "Live queries: resource, query, result, the ids each bears on.",
        "not_done": "What the pass could not do.",
    }),
    "datasets": ("Databases, accessions and datasets the lab uses.", {
        "id": "D01 onwards.", "resource": "Resource.", "identifier": "Accession, key or query.", "holds": "What it holds.",
        "verified": "How and when it was verified.", "access": "Where to get it.", "note": "Notes.",
    }),
    "federal_projects": ("US federal awards in and around the field.", {
        "id": "F01 onwards.", "agency": "Agency and mechanism.", "award": "Award number.", "title": "Title.", "pis": "Principal investigators.",
        "start": "Start date.", "end": "End date.", "amount": "Amount, with its source.", "status": "Status and how it was confirmed.",
        "relevance": "Why it is tracked.", "source": "Where the record lives.",
    }),
}


def infer(items):
    keys = {}
    for it in items:
        for k, v in it.items():
            keys.setdefault(k, set()).add(type(v).__name__)
    required = [k for k in keys if all(k in it for it in items)]
    props = {}
    m = {"str": "string", "int": "integer", "float": "number", "bool": "boolean", "list": "array", "dict": "object", "NoneType": "null"}
    for k, ts in keys.items():
        t = sorted({m[x] for x in ts})
        if "integer" in t and "number" in t:
            t.remove("integer")
        props[k] = {"type": t[0] if len(t) == 1 else t}
    return props, required


def main():
    os.makedirs(OUT, exist_ok=True)
    index = []
    for fn in sorted(os.listdir(DATA)):
        if not fn.endswith(".json"):
            continue
        name = fn[:-5]
        doc = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
        items = doc.get("items") if isinstance(doc, dict) else None
        if not isinstance(items, list) or not items or not all(isinstance(i, dict) for i in items):
            continue
        props, required = infer(items)
        title, desc = DESCRIBE.get(name, (doc.get("meta", {}).get("note", "") or name, {}))
        for k, d in desc.items():
            if k in props:
                props[k]["description"] = d
        if name == "claims":
            props["grade"]["enum"] = GRADES
            props["id"]["pattern"] = "^C[0-9]{2,}$"
        if name == "literature":
            props["id"]["pattern"] = "^P[0-9]{2,}$"
        if name == "studies":
            props["id"]["pattern"] = "^ST[0-9]{2,}$"
            props["phase"]["enum"] = [0, 1, 2, 3]
            props["cost"]["enum"] = ["$", "$$", "$$$"]
        schema = {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "$id": f"https://space.research.university/schemas/{name}.schema.json",
            "title": name, "description": title, "type": "object",
            "required": ["items"],
            "properties": {
                "meta": {"type": "object"},
                "items": {"type": "array", "items": {"type": "object", "required": sorted(required), "properties": props}},
            },
        }
        with open(os.path.join(OUT, f"{name}.schema.json"), "w", encoding="utf-8") as f:
            json.dump(schema, f, ensure_ascii=False, indent=1)
        index.append({"name": name, "records": len(items), "schema": f"schemas/{name}.schema.json",
                      "json": f"data/{name}.json", "csv": f"data/csv/{name}.csv", "description": title})
    with open(os.path.join(OUT, "index.json"), "w", encoding="utf-8") as f:
        json.dump({"datasets": index}, f, ensure_ascii=False, indent=1)
    print(f"schemas: {len(index)} written to {OUT}")


if __name__ == "__main__":
    main()
