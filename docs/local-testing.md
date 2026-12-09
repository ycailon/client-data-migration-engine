# Local validation (no GitHub Actions or payment method)

This project uses **local testing only**. GitHub Actions has been removed from the portfolio branch; no hosted runner or credit card is needed.

## Requirements

- Python 3.11 or 3.12 recommended (the declared package requires Python 3.11+).
- Internet access for the initial Python dependency installation, or a locally available package cache.
- No PostgreSQL instance is needed for the standard tests or synthetic example.

## Windows PowerShell

From the project root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest -q
python -m ruff check src tests scripts
python scripts/build_portfolio_demo.py --verify
```

You can use a supported installed Python version instead of `py -3.11`. If PowerShell prevents activation, call `.\.venv\Scripts\python.exe` directly instead of changing your machine-wide execution policy.

## macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest -q
python -m ruff check src tests scripts
python scripts/build_portfolio_demo.py --verify
```

On systems with `make`, the same three checks are available as `make verify-local`.

## Synthetic demo expected outcome

```json
{
  "source_rows": 4,
  "valid_rows": 2,
  "rejected_rows": 1,
  "duplicate_rows": 1,
  "loaded_to_database": 0
}
```

The demo verifies the committed synthetic summary and visual's embedded counts against the actual migration output. Outputs are written to ignored `output/portfolio_demo/`, including `valid_records.csv`, `rejected_records.csv`, `duplicates.csv`, and `migration_summary.json`.

## Verification boundary

These are **unit and offline integration-style tests**, not a full production certification. The PostgreSQL append path needs a running database for independent integration testing; cloud deployment, data privacy controls, and cross-run idempotency are not verified here.

Run the checks again when changing the source code, mapping configuration, or sample artifacts. When opening a GitHub pull request, include your executed commands and results in the PR description.
