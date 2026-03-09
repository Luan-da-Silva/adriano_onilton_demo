"""Tests for the io module and the clean_rainfall integration pipeline."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from rainfall_cleaner import clean_rainfall
from rainfall_cleaner.io import load_raw, save_cleaned, save_summary


# ---------------------------------------------------------------------------
# load_raw
# ---------------------------------------------------------------------------


def test_load_raw_returns_dataframe(tmp_path: Path) -> None:
    """Verify that a CSV file is loaded correctly into a DataFrame."""
    csv_path = tmp_path / "test.csv"
    df = pd.DataFrame({"A": [1, 2], "B": [3, 4]})
    df.to_csv(csv_path, index=False)

    result = load_raw(csv_path)
    assert isinstance(result, pd.DataFrame)
    assert list(result.columns) == ["A", "B"]
    assert len(result) == 2


def test_load_raw_file_not_found(tmp_path: Path) -> None:
    """Verify that FileNotFoundError is raised when the file does not exist."""
    with pytest.raises(FileNotFoundError):
        load_raw(tmp_path / "nonexistent.csv")


def test_load_raw_accepts_path_object(tmp_path: Path) -> None:
    """Verify that load_raw accepts a pathlib.Path object."""
    csv_path = tmp_path / "test.csv"
    pd.DataFrame({"X": [1]}).to_csv(csv_path, index=False)
    result = load_raw(Path(csv_path))
    assert len(result) == 1


# ---------------------------------------------------------------------------
# save_cleaned
# ---------------------------------------------------------------------------


def test_save_cleaned_writes_file(tmp_path: Path) -> None:
    """Verify that a DataFrame is written to disk as a CSV file."""
    df = pd.DataFrame(
        {
            "Date": ["2024-01-01"],
            "Region": ["North"],
            "Rainfall(mm)": [12.5],
        }
    )
    out_path = tmp_path / "out" / "cleaned.csv"
    save_cleaned(df, out_path)

    assert out_path.exists()


def test_save_cleaned_content_matches(tmp_path: Path) -> None:
    """Verify that the written CSV has the correct content."""
    df = pd.DataFrame(
        {
            "Date": ["2024-01-01"],
            "Region": ["North"],
            "Rainfall(mm)": [12.5],
        }
    )
    out_path = tmp_path / "cleaned.csv"
    save_cleaned(df, out_path)

    loaded = pd.read_csv(out_path)
    assert list(loaded.columns) == ["Date", "Region", "Rainfall(mm)"]
    assert len(loaded) == 1
    assert loaded["Rainfall(mm)"].iloc[0] == pytest.approx(12.5)


def test_save_cleaned_creates_parent_dirs(tmp_path: Path) -> None:
    """Verify that missing parent directories are created automatically."""
    out_path = tmp_path / "a" / "b" / "c" / "cleaned.csv"
    save_cleaned(pd.DataFrame({"X": [1]}), out_path)
    assert out_path.exists()


# ---------------------------------------------------------------------------
# save_summary
# ---------------------------------------------------------------------------


def test_save_summary_writes_file(tmp_path: Path) -> None:
    """Verify that a summary text file is written to disk."""
    df = pd.DataFrame({"Rainfall(mm)": [10.0, 20.0, 30.0]})
    out_path = tmp_path / "summary.txt"
    save_summary(df, out_path)
    assert out_path.exists()


def test_save_summary_contains_column_name(tmp_path: Path) -> None:
    """Verify that the summary file contains the column name."""
    df = pd.DataFrame({"Rainfall(mm)": [10.0, 20.0, 30.0]})
    out_path = tmp_path / "summary.txt"
    save_summary(df, out_path)
    content = out_path.read_text(encoding="utf-8")
    assert "Rainfall(mm)" in content


def test_save_summary_creates_parent_dirs(tmp_path: Path) -> None:
    """Verify that missing parent directories are created automatically."""
    out_path = tmp_path / "nested" / "dir" / "summary.txt"
    save_summary(pd.DataFrame({"X": [1]}), out_path)
    assert out_path.exists()


# ---------------------------------------------------------------------------
# clean_rainfall — integration test
# ---------------------------------------------------------------------------


@pytest.fixture()
def messy_csv(tmp_path: Path) -> Path:
    """Write a small messy rainfall CSV and return its path."""
    rows = [
        # valid row
        {"Date": "2024-01-01", "Rainfall(mm)": " 12.5 ", "Region": "North", "Note": "ok"},
        # invalid date — should be dropped
        {"Date": "junk_row", "Rainfall(mm)": "junk", "Region": "??", "Note": "bad"},
        # missing date — should be dropped
        {"Date": "", "Rainfall(mm)": "", "Region": "West", "Note": "missing"},
        # valid row with comma decimal
        {"Date": "2024-01-05", "Rainfall(mm)": "20,3", "Region": "north", "Note": "ok"},
        # exact duplicate of previous row — should be removed
        {"Date": "2024-01-05", "Rainfall(mm)": "20,3", "Region": "north", "Note": "ok"},
    ]
    csv_path = tmp_path / "messy_rainfall.csv"
    pd.DataFrame(rows).to_csv(csv_path, index=False)
    return csv_path


def test_clean_rainfall_returns_dataframe(messy_csv: Path, tmp_path: Path) -> None:
    """Verify that the pipeline returns a pandas DataFrame."""
    result = clean_rainfall(messy_csv, tmp_path / "results")
    assert isinstance(result, pd.DataFrame)


def test_clean_rainfall_output_columns(messy_csv: Path, tmp_path: Path) -> None:
    """Verify that the output has the expected column names."""
    result = clean_rainfall(messy_csv, tmp_path / "results")
    assert list(result.columns) == ["Date", "Region", "Rainfall(mm)"]


def test_clean_rainfall_row_count(messy_csv: Path, tmp_path: Path) -> None:
    """Verify that duplicates and invalid rows are removed (2 rows remain)."""
    result = clean_rainfall(messy_csv, tmp_path / "results")
    assert len(result) == 2


def test_clean_rainfall_numeric_values(messy_csv: Path, tmp_path: Path) -> None:
    """Verify that rainfall values are correctly parsed and sorted by date."""
    result = clean_rainfall(messy_csv, tmp_path / "results")
    # After sorting by date: 2024-01-01 first (12.5), then 2024-01-05 (20.3)
    assert result["Rainfall(mm)"].tolist() == pytest.approx([12.5, 20.3])


def test_clean_rainfall_region_title_cased(messy_csv: Path, tmp_path: Path) -> None:
    """Verify that the Region column is title-cased in the output."""
    result = clean_rainfall(messy_csv, tmp_path / "results")
    assert set(result["Region"]) == {"North"}


def test_clean_rainfall_writes_cleaned_csv(messy_csv: Path, tmp_path: Path) -> None:
    """Verify that cleaned_rainfall.csv is written to the output directory."""
    out_dir = tmp_path / "results"
    clean_rainfall(messy_csv, out_dir)
    assert (out_dir / "cleaned_rainfall.csv").exists()


def test_clean_rainfall_writes_summary(messy_csv: Path, tmp_path: Path) -> None:
    """Verify that summary.txt is written to the output directory."""
    out_dir = tmp_path / "results"
    clean_rainfall(messy_csv, out_dir)
    assert (out_dir / "summary.txt").exists()
