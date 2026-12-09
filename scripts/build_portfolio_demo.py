"""Run and verify the committed synthetic client-migration demonstration.

This intentionally calls the same public engine used by the normal CLI.
Generated client-shaped records are fictional; outputs stay in ignored output/.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from migration_engine.config import load_client_config
from migration_engine.engine import run_migration

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_KEYS = (
    "source_rows",
    "valid_rows",
    "rejected_rows",
    "duplicate_rows",
    "loaded_to_database",
)


def build_demo(output_dir: Path) -> dict[str, int]:
    result = run_migration(
        input_path=ROOT / "examples" / "demo_source.csv",
        client_config=load_client_config(ROOT / "config" / "clients" / "client_a.yaml"),
        output_dir=output_dir,
    )
    return {key: int(result.summary[key]) for key in EXPECTED_KEYS}


def verify_published_demo(counts: dict[str, int]) -> None:
    committed = json.loads((ROOT / "examples" / "demo_summary.json").read_text(
        encoding="utf-8"
    ))
    if committed.get("dataset") != "synthetic":
        raise AssertionError("Published example must be labeled synthetic.")

    expected = {key: committed[key] for key in EXPECTED_KEYS}
    if counts != expected:
        raise AssertionError(f"Published demo differs from actual pipeline: {counts} != {expected}")

    graphic = (ROOT / "docs" / "assets" / "migration-results.svg").read_text(
        encoding="utf-8"
    )
    displayed = {
        "source_rows": "data-source-rows",
        "valid_rows": "data-valid-rows",
        "rejected_rows": "data-rejected-rows",
        "duplicate_rows": "data-duplicate-rows",
    }
    for key, attr in displayed.items():
        if f'{attr}="{counts[key]}"' not in graphic:
            raise AssertionError(f"Published SVG is out of sync for {key}.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, default=ROOT / "output" / "portfolio_demo"
    )
    parser.add_argument(
        "--verify", action="store_true", help="Compare with committed demo artifacts."
    )
    args = parser.parse_args()
    counts = build_demo(args.output)
    if args.verify:
        verify_published_demo(counts)
        print("Published synthetic demo verified against the actual migration engine.")
    print(json.dumps(counts, indent=2))


if __name__ == "__main__":
    main()
