.PHONY: install test build pdf brief serve engine schemas check radar live notebooks all

install:
	pip install -e ".[server,engines,pdf,notebooks,dev]"

test:
	python -m pytest tests -q

schemas:
	python scripts/make_claims.py && python scripts/make_studies.py && python scripts/make_schemas.py

build: schemas
	python scripts/build.py

pdf: build
	python scripts/build_pdf.py

brief: build
	python scripts/build_brief.py

serve: build
	python -m uvicorn server.app:app --host 0.0.0.0 --port 8000

engine:
	python engines/claude_science/run_protocols.py && python scripts/import_engine_runs.py

check: build
	python scripts/check_pages.py --all

radar:
	python scripts/radar.py

live:
	python scripts/live_checks.py

notebooks:
	python scripts/make_notebooks.py && jupyter nbconvert --to notebook --execute --inplace notebooks/01_*.ipynb notebooks/02_*.ipynb notebooks/03_*.ipynb

all: test build pdf brief
