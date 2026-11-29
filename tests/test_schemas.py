"""Every data file validates against its schema in schemas/ (written by scripts/make_schemas.py)."""
import json
import os

import pytest

jsonschema = pytest.importorskip("jsonschema")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = json.load(open(os.path.join(ROOT, "schemas", "index.json")))["datasets"]


@pytest.mark.parametrize("entry", INDEX, ids=[e["name"] for e in INDEX])
def test_data_matches_schema(entry):
    schema = json.load(open(os.path.join(ROOT, entry["schema"])))
    data = json.load(open(os.path.join(ROOT, entry["json"])))
    jsonschema.validate(data, schema)


def test_every_data_file_has_a_schema():
    named = {e["name"] for e in INDEX}
    for fn in os.listdir(os.path.join(ROOT, "data")):
        if fn.endswith(".json"):
            doc = json.load(open(os.path.join(ROOT, "data", fn)))
            if isinstance(doc, dict) and isinstance(doc.get("items"), list) and doc["items"]:
                assert fn[:-5] in named, f"{fn} has no schema; run scripts/make_schemas.py"
