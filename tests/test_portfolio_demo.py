"""Regression checks for public migration examples and boundary conditions."""

from pathlib import Path

import pandas as pd
import pytest

from migration_engine.config import load_client_config
from migration_engine.engine import run_migration
from migration_engine.io import read_input_file

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "clients" / "client_a.yaml"


def test_published_synthetic_demo_counts_and_normalization(tmp_path: Path):
    result = run_migration(
        ROOT / "examples" / "demo_source.csv",
        load_client_config(CONFIG),
        tmp_path,
    )
    assert result.summary["source_rows"] == 4
    assert result.summary["valid_rows"] == 2
    assert result.summary["rejected_rows"] == 1
    assert result.summary["duplicate_rows"] == 1
    assert result.summary["loaded_to_database"] == 0
    assert result.valid.iloc[0]["email"] == "juan@example.com"
    assert result.valid.iloc[0]["phone"] == "+639171234567"
    assert result.valid.iloc[0]["first_name"] == "Juan"
    assert result.duplicates.iloc[0]["email"] == "juan@example.com"
    assert "first_name" in result.rejected.iloc[0]["_rejection_reason"]
    assert result.rejected.iloc[0]["_source_row"] == 3
    assert (
        result.summary["source_rows"]
        == result.summary["valid_rows"]
        + result.summary["rejected_rows"]
        + result.summary["duplicate_rows"]
    )


def test_empty_csv_generates_reconciled_zero_row_summary(tmp_path: Path):
    source = tmp_path / "empty.csv"
    pd.DataFrame(columns=["Customer ID", "First Name", "Last Name"]).to_csv(
        source, index=False
    )
    result = run_migration(source, load_client_config(CONFIG), tmp_path / "out")
    assert result.summary["source_rows"] == 0
    assert result.summary["valid_rows"] == 0
    assert result.summary["rejected_rows"] == 0
    assert result.summary["duplicate_rows"] == 0
    assert (tmp_path / "out" / "migration_summary.json").is_file()


def test_missing_source_column_is_a_visible_error(tmp_path: Path):
    source = tmp_path / "missing.csv"
    pd.DataFrame([{"Customer ID": "A-1", "First Name": "Ana"}]).to_csv(
        source, index=False
    )
    with pytest.raises(ValueError, match="Last Name"):
        run_migration(source, load_client_config(CONFIG), tmp_path / "out")


def test_duplicate_email_and_phone_reported_once_per_row(tmp_path: Path):
    source = tmp_path / "duplicated.csv"
    pd.DataFrame(
        [
            {
                "Customer ID": "A",
                "First Name": "Ana",
                "Last Name": "Reyes",
                "Mobile": "09171234567",
                "Email Address": "ana@example.com",
            },
            {
                "Customer ID": "B",
                "First Name": "Ben",
                "Last Name": "Santos",
                "Mobile": "+639171234567",
                "Email Address": "ben@example.com",
            },
            {
                "Customer ID": "C",
                "First Name": "Carla",
                "Last Name": "Dela Cruz",
                "Mobile": "09181234567",
                "Email Address": "ANA@EXAMPLE.COM",
            },
        ]
    ).to_csv(source, index=False)
    result = run_migration(source, load_client_config(CONFIG), tmp_path / "out")
    assert (result.summary["valid_rows"], result.summary["duplicate_rows"]) == (1, 2)


def test_invalid_email_is_rejected_with_reason(tmp_path: Path):
    source = tmp_path / "invalid_email.csv"
    pd.DataFrame(
        [{
            "Customer ID": "A",
            "First Name": "Ana",
            "Last Name": "Reyes",
            "Email Address": "not-an-email",
        }]
    ).to_csv(source, index=False)
    result = run_migration(source, load_client_config(CONFIG), tmp_path / "out")
    assert result.summary["rejected_rows"] == 1
    assert "email" in result.rejected.iloc[0]["_rejection_reason"]


def test_xlsx_source_uses_same_mapping_and_normalizers(tmp_path: Path):
    source = tmp_path / "customer.xlsx"
    pd.DataFrame(
        [{
            "Customer ID": "A-01",
            "First Name": " ana ",
            "Last Name": "REYES",
            "Mobile": "09171234567",
        }]
    ).to_excel(source, index=False)
    result = run_migration(source, load_client_config(CONFIG), tmp_path / "out")
    assert result.summary["valid_rows"] == 1
    assert result.valid.iloc[0]["first_name"] == "Ana"
    assert result.valid.iloc[0]["last_name"] == "Reyes"


def test_unsupported_input_format_is_not_silently_loaded(tmp_path: Path):
    path = tmp_path / "source.txt"
    path.write_text("not a csv", encoding="utf-8")
    with pytest.raises(ValueError, match="Unsupported file type"):
        read_input_file(path)
