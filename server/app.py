"""A small FastAPI server for the virtual lab.

  pip install fastapi uvicorn
  python -m uvicorn server.app:app --reload
  open http://127.0.0.1:8000/

Two jobs:

1. **Serve the built book** at `/`, so the lab works without a separate static server.
2. **Proxy the public scientific APIs** at `/api/db/...`. Several of them do not send
   permissive cross-origin headers, which a browser cannot override; the browser console in
   the book falls back to telling the reader to use this. Only the endpoints listed in
   ALLOWED below are reachable, so this cannot be used as an open proxy.

It also exposes the models over REST at `/api/sim/...`, which is the same `labcore` code the
browser, the figures and the tests use. Nothing here is required to read the book.
"""
from __future__ import annotations

import os
import sys
from typing import Any, Dict, List, Optional

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from fastapi import FastAPI, HTTPException, Query  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.responses import JSONResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from pydantic import BaseModel, Field  # noqa: E402

from labcore import cell, frog, colligative, benchmarks  # noqa: E402

app = FastAPI(
    title="Frozen Alive — virtual lab",
    description="Models and database access for space.research.university",
    version="1.0.0",
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET", "POST"],
                   allow_headers=["*"])

# --------------------------------------------------------------------------- models
class CellRequest(BaseModel):
    preset: str = Field("frog_liver", description="frog_liver or human_hepatocyte")
    rate_c_per_min: float = 2.0
    to_c: float = -20.0
    hold_min: float = 0.0
    cpa_osm: float = 0.0
    ps_um_min: float = 0.0
    record_every_min: float = 0.05


class FrogRequest(BaseModel):
    temp_c: float = -2.5
    hours: float = 48.0
    urea_mM: float = 10.0
    glycogen0: float = 1000.0
    cycles: int = 0
    record_every_h: float = 0.25


@app.post("/api/sim/cell", tags=["models"])
def sim_cell(req: CellRequest) -> Dict[str, Any]:
    """Cell and tissue water transport during freezing. Same code as the browser widget."""
    if req.preset not in cell.PRESETS:
        raise HTTPException(400, f"unknown preset; choose one of {list(cell.PRESETS)}")
    p = cell.CellParams.preset(req.preset, cpa_osm=req.cpa_osm, ps_um_min=req.ps_um_min)
    segments: List[dict] = [{"rate": req.rate_c_per_min, "to": req.to_c}]
    if req.hold_min > 0:
        segments.append({"hold": req.hold_min})
    res = cell.simulate(p, cell.Protocol(segments=segments), record_every=req.record_every_min)
    return res


@app.post("/api/sim/frog", tags=["models"])
def sim_frog(req: FrogRequest) -> Dict[str, Any]:
    """Whole-frog freezing and glucose mobilisation, calibrated to Storey & Storey 1986."""
    p = frog.FrogParams.calibrated(urea_mM=req.urea_mM, glycogen0=req.glycogen0)
    proto = (frog.FrogProtocol.freeze_thaw_cycles(req.cycles, req.temp_c, 3.0, 12, 12, req.hours)
             if req.cycles > 0 else frog.FrogProtocol([{"temp": req.temp_c, "hours": req.hours}]))
    return frog.simulate(p, proto, record_every=req.record_every_h)


@app.get("/api/sim/colligative", tags=["models"])
def sim_colligative(osm: float = Query(0.3, gt=0), temp_c: float = Query(-5.0, lt=0)):
    """Melting point, ice fraction and freeze concentration for an ideal solution."""
    frac = colligative.ice_fraction(osm, temp_c)
    return {
        "osmolality": osm, "temperature_c": temp_c,
        "melting_point_c": colligative.melting_point_c(osm),
        "ice_fraction": frac,
        "residual_osmolality": colligative.residual_concentration(osm, temp_c),
        "latent_heat_j_per_g_water": colligative.latent_heat_released(1.0, frac),
        "caution": ("Ideal-solution approximation; above about 1 osmol/kg real solutions deviate."
                    if colligative.residual_concentration(osm, temp_c) > 1 else None),
    }


@app.get("/api/benchmarks", tags=["models"])
def get_benchmarks():
    return {"items": benchmarks.BENCHMARKS}


# --------------------------------------------------------------------------- corpus
@app.get("/api/corpus/{name}", tags=["corpus"])
def corpus(name: str):
    """Serve any corpus data file by name, e.g. /api/corpus/claims."""
    path = os.path.join(ROOT, "data", f"{name}.json")
    if not os.path.isfile(path) or "/" in name or "\\" in name:
        raise HTTPException(404, "no such corpus file")
    import json
    return json.load(open(path, encoding="utf-8"))


# --------------------------------------------------------------------------- db proxy
ALLOWED = {
    "ncbi": "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/",
    "uniprot": "https://rest.uniprot.org/",
    "europepmc": "https://www.ebi.ac.uk/europepmc/webservices/rest/",
    "openalex": "https://api.openalex.org/",
    "crossref": "https://api.crossref.org/",
    "gbif": "https://api.gbif.org/v1/",
    "inaturalist": "https://api.inaturalist.org/v1/",
    "osdr": "https://osdr.nasa.gov/osdr/data/",
    "clinicaltrials": "https://clinicaltrials.gov/api/v2/",
    "ncbi-datasets": "https://api.ncbi.nlm.nih.gov/datasets/v2/",
    "nsf": "https://api.nsf.gov/services/v1/",
    "alphafold": "https://alphafold.ebi.ac.uk/api/",
    "pubchem": "https://pubchem.ncbi.nlm.nih.gov/rest/pug/",
    "rcsb": "https://data.rcsb.org/rest/v1/",
}


@app.get("/api/db/{service}/{path:path}", tags=["databases"])
def db_proxy(service: str, path: str, request_query: Optional[str] = None):
    """Forward a request to one of the allowed public APIs.

    Only the services in ALLOWED can be reached, and only by appending a path to their fixed
    base URL, so this is not a general-purpose proxy.
    """
    import urllib.parse
    import urllib.request
    import json as _json

    base = ALLOWED.get(service)
    if not base:
        raise HTTPException(404, f"unknown service; allowed: {sorted(ALLOWED)}")
    qs = request_query or ""
    url = base + path + (("?" + qs) if qs else "")
    req = urllib.request.Request(url, headers={
        "User-Agent": "frozen-alive/1.0 (space.research.university)",
        "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            body = r.read().decode("utf-8", "replace")
            ct = r.headers.get("Content-Type", "")
    except Exception as e:  # noqa: BLE001
        raise HTTPException(502, f"upstream request failed: {e}")
    if "json" in ct:
        try:
            return JSONResponse(_json.loads(body))
        except ValueError:
            pass
    return JSONResponse({"url": url, "content_type": ct, "body": body[:200000]})


@app.post("/api/db/reporter", tags=["databases"])
def reporter_search(body: Dict[str, Any]):
    """Forward a search to NIH RePORTER v2 (POST /v2/projects/search). Body as RePORTER documents it."""
    import json as _json
    import urllib.request

    req = urllib.request.Request("https://api.reporter.nih.gov/v2/projects/search",
                                 data=_json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json",
                                          "User-Agent": "frozen-alive/1.0 (space.research.university)"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return JSONResponse(_json.loads(r.read().decode("utf-8", "replace")))
    except Exception as e:  # noqa: BLE001
        raise HTTPException(502, f"upstream request failed: {e}")


# --------------------------------------------------------------------------- research engines
class EngineRequest(BaseModel):
    hold_c: float = Field(-15.0, ge=-40, le=0)
    nucleation: bool = True
    nucleation_c: float = Field(-1.5, ge=-5, le=0)
    ramp_c_per_min: float = Field(-0.1, ge=-5, le=-0.01)
    hold_hours: float = Field(24.0, gt=0, le=240)
    rewarm_c_per_min: float = Field(0.5, gt=0, le=20)
    geometry: str = Field("slab", description="slab | cylinder | sphere")
    half_thickness_mm: float = Field(0.15, gt=0, le=50)
    cocktail: str = Field("mammalian_pf", description="mammalian_pf | frog")
    c_3omg: float = 0.20
    peg_osm: float = 0.015
    c_glycerol: float = 0.0


@app.post("/api/engines/stefan-kk", tags=["research engines"])
def engine_stefan_kk(req: EngineRequest) -> Dict[str, Any]:
    """Run one protocol arm through the Claude Science Stefan + Kedem-Katchalsky engine.

    Provisional: see engines/claude_science/README.md. Takes tens of seconds per arm.
    The response never includes a survival or viability estimate.
    """
    eng = os.path.join(ROOT, "engines", "claude_science")
    if eng not in sys.path:
        sys.path.insert(0, eng)
    import numpy as np
    import params_woodfrog as P
    import woodfrog_cryosim as W

    if req.geometry not in ("slab", "cylinder", "sphere"):
        raise HTTPException(400, "geometry must be slab, cylinder or sphere")
    if req.cocktail == "frog":
        sol = P.baseline_solutes_frog()
    else:
        kw = {"c_3omg": req.c_3omg, "peg_osm": req.peg_osm}
        if req.c_glycerol:
            kw["c_glycerol"] = req.c_glycerol
        sol = P.mammalian_pf_solutes(**kw)
    proto = P.Protocol(name="api", T_hold=req.hold_c, T_nucleation=req.nucleation_c,
                       ramp_C_per_min=req.ramp_c_per_min, hold_hours=req.hold_hours,
                       rewarm_C_per_min=req.rewarm_c_per_min,
                       allow_nucleation=req.nucleation, solutes=sol)
    geom = P.Geometry(shape=req.geometry, half_thickness_m=req.half_thickness_mm / 1000,
                      n_nodes=21 if req.geometry == "slab" else 31,
                      h_surface=500.0 if req.geometry == "slab" else 150.0)
    r = W.run_simulation(proto, geom, P.ThermalParams(), P.CellParams(),
                         dt_ramp_min=0.25, dt_hold_min=5.0)
    step = max(1, len(r.t_min) // 400)
    return {
        "status": "provisional — see engines/claude_science/README.md",
        "tf0_c": r.Tf0,
        "ice_max_fraction_of_water": float(r.ice_mean.max()),
        "v_over_v0_min_core": float(r.vol_core.min()),
        "max_core_bath_lag_c": float(np.max(np.abs(r.T_core - r.T_bath))),
        "series": {
            "time_min": r.t_min[::step].tolist(), "t_bath_c": r.T_bath[::step].tolist(),
            "t_core_c": r.T_core[::step].tolist(), "ice_fraction": r.ice_mean[::step].tolist(),
            "v_over_v0_core": r.vol_core[::step].tolist(),
        },
    }


@app.get("/api/health", tags=["meta"])
def health():
    import json
    info_path = os.path.join(ROOT, "site", "build-info.json")
    built = json.load(open(info_path))["built"] if os.path.isfile(info_path) else None
    return {"ok": True, "labcore": __import__("labcore").__version__,
            "site_built": built, "services": sorted(ALLOWED)}


SITE = os.path.join(ROOT, "site")
if os.path.isdir(SITE):
    app.mount("/", StaticFiles(directory=SITE, html=True), name="site")
