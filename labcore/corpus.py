"""Read the Frozen Alive corpus from Python.

    from labcore import corpus

    corpus.claims(grade="open")              # list of claim dicts
    corpus.claim("C35")["detail"]
    corpus.sources("C14")                    # the literature rows a claim rests on
    corpus.literature(verified="Verified")
    corpus.studies(phase=0)
    corpus.programme("RP4")
    corpus.grade_counts()                    # {'established': 27, ...}
    corpus.to_frame("claims")                # pandas DataFrame, if pandas is installed

Everything comes from the JSON files in data/, the same files that build the website,
the PDFs and the atlas. Nothing here touches the network.
"""
from __future__ import annotations

import json
import os
from functools import lru_cache
from typing import Any, Dict, List, Optional

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("FROZEN_ALIVE_DATA", os.path.join(ROOT, "data"))


@lru_cache(maxsize=None)
def load(name: str) -> Dict[str, Any]:
    """The whole data file, meta and items."""
    with open(os.path.join(DATA, f"{name}.json"), encoding="utf-8") as f:
        return json.load(f)


def items(name: str) -> List[Dict[str, Any]]:
    return load(name).get("items", [])


def by_id(name: str) -> Dict[str, Dict[str, Any]]:
    return {it["id"]: it for it in items(name) if "id" in it}


def available() -> List[str]:
    return sorted(f[:-5] for f in os.listdir(DATA) if f.endswith(".json"))


# ------------------------------------------------------------------ claims
def claims(grade: Optional[str] = None, domain: Optional[str] = None, chapter: Optional[int] = None) -> List[Dict[str, Any]]:
    out = items("claims")
    if grade:
        out = [c for c in out if c["grade"] == grade]
    if domain:
        out = [c for c in out if c["domain"].lower() == domain.lower()]
    if chapter is not None:
        out = [c for c in out if c.get("chapter") == chapter]
    return out


def claim(cid: str) -> Dict[str, Any]:
    return by_id("claims")[cid]


def grade_counts() -> Dict[str, int]:
    out: Dict[str, int] = {}
    for c in items("claims"):
        out[c["grade"]] = out.get(c["grade"], 0) + 1
    return out


def sources(cid: str) -> List[Dict[str, Any]]:
    """Resolve a claim's refs to rows in whichever collection holds them."""
    pools = {}
    for name in ("literature", "datasets", "federal_projects", "labs", "space_track", "citizen_science", "funding_programs"):
        try:
            pools.update(by_id(name))
        except FileNotFoundError:
            pass
    return [pools[r] for r in claim(cid).get("refs", []) if r in pools]


def history(cid: str) -> List[Dict[str, Any]]:
    return claim(cid).get("history", [])


# ------------------------------------------------------------------ everything else
def literature(verified: Optional[str] = None, year_from: Optional[int] = None) -> List[Dict[str, Any]]:
    out = items("literature")
    if verified:
        out = [p for p in out if (p.get("verified") or "").startswith(verified)]
    if year_from:
        out = [p for p in out if (p.get("year") or 0) >= year_from]
    return out


def studies(phase: Optional[int] = None) -> List[Dict[str, Any]]:
    out = items("studies")
    return [s for s in out if phase is None or s["phase"] == phase]


def programme(pid: str) -> Dict[str, Any]:
    return by_id("programmes")[pid]


def parameters() -> List[Dict[str, Any]]:
    """Measured inputs for the models (V01...), including the named gaps."""
    return items("vl_inputs")


def to_frame(name: str):
    """A pandas DataFrame of any data file's items. Lists are joined with ', '."""
    import pandas as pd  # optional dependency

    rows = [{k: (", ".join(map(str, v)) if isinstance(v, list) else v) for k, v in it.items()
             if not isinstance(v, dict)} for it in items(name)]
    return pd.DataFrame(rows)
