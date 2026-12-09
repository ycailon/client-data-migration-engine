.PHONY: install test lint verify-local sample postgres

install:
	pip install -e ".[dev]"

test:
	pytest

lint:
	ruff check src tests scripts

verify-local:
	python -m pytest -q
	python -m ruff check src tests scripts
	python scripts/build_portfolio_demo.py --verify

sample:
	python scripts/generate_sample_data.py --rows 1000

postgres:
	docker compose up -d postgres
