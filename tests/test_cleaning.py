"""Tests for the cleaning module."""
from __future__ import annotations

import pandas as pd
import pytest

from rainfall_cleaner.cleaning import (
    clean_text_columns,
    deduplicate,
    normalize_numeric,
    parse_dates,
)


# ---------------------------------------------------------------------------
# clean_text_columns
# ---------------------------------------------------------------------------


def test_clean_text_columns_strips_whitespace() -> None:
    """Verify that leading/trailing whitespace is stripped from string columns."""
    df = pd.DataFrame(
        {
            "Region": ["  north  ", " South ", "EAST"],
            "Note": [" ok ", "error ", " missing"],
        }
    )
    result = clean_text_columns(df)
    assert result["Region"].tolist() == ["North", "South", "East"]
    assert result["Note"].tolist() == ["ok", "error", "missing"]


def test_clean_text_columns_title_cases_region() -> None:
    """Verify that the Region column is title-cased."""
    df = pd.DataFrame({"Region": ["north", "SOUTH", "east"]})
    result = clean_text_columns(df)
    assert result["Region"].tolist() == ["North", "South", "East"]


def test_clean_text_columns_no_region_column() -> None:
    """Verify that the function handles DataFrames without a Region column."""
    df = pd.DataFrame({"Note": ["  ok  ", " error "]})
    result = clean_text_columns(df)
    assert result["Note"].tolist() == ["ok", "error"]


def test_clean_text_columns_does_not_mutate_input() -> None:
    """Verify that the original DataFrame is not modified."""
    df = pd.DataFrame({"Region": ["  north  "]})
    _ = clean_text_columns(df)
    assert df["Region"].iloc[0] == "  north  "


# ---------------------------------------------------------------------------
# parse_dates
# ---------------------------------------------------------------------------


def test_parse_dates_valid_iso_dates() -> None:
    """Verify that valid ISO-format dates are parsed correctly."""
    df = pd.DataFrame({"Date": ["2024-01-01", "2024-01-05"]})
    result = parse_dates(df, "Date")
    assert "Date_parsed" in result.columns
    assert len(result) == 2
    assert result["Date_parsed"].notna().all()


def test_parse_dates_drops_invalid() -> None:
    """Verify that invalid dates become NaT and rows are dropped."""
    df = pd.DataFrame({"Date": ["2024-01-01", "junk_row", "", "2024-01-05"]})
    result = parse_dates(df, "Date")
    assert len(result) == 2
    assert result["Date_parsed"].notna().all()


def test_parse_dates_adds_parsed_column() -> None:
    """Verify that a Date_parsed column is added to the returned DataFrame."""
    df = pd.DataFrame({"Date": ["2024-01-01"]})
    result = parse_dates(df, "Date")
    assert "Date_parsed" in result.columns


def test_parse_dates_does_not_mutate_input() -> None:
    """Verify that the original DataFrame is not modified."""
    df = pd.DataFrame({"Date": ["2024-01-01", "junk"]})
    _ = parse_dates(df, "Date")
    assert len(df) == 2


# ---------------------------------------------------------------------------
# normalize_numeric
# ---------------------------------------------------------------------------


def test_normalize_numeric_comma_decimal_separator() -> None:
    """Verify that comma decimal separators are converted to dots."""
    df = pd.DataFrame({"Rainfall(mm)": ["20,3", "12.5"]})
    result = normalize_numeric(df, "Rainfall(mm)")
    assert result["Rainfall_norm"].tolist() == pytest.approx([20.3, 12.5])


def test_normalize_numeric_nan_imputation_with_median() -> None:
    """Verify that NaN values are imputed with the column median."""
    df = pd.DataFrame({"Rainfall(mm)": ["10.0", "nan", "20.0"]})
    result = normalize_numeric(df, "Rainfall(mm)")
    # median of [10.0, 20.0] == 15.0
    assert result["Rainfall_norm"].iloc[1] == pytest.approx(15.0)


def test_normalize_numeric_strips_whitespace() -> None:
    """Verify that spaces within numeric strings are removed."""
    df = pd.DataFrame({"Rainfall(mm)": [" 12.5 ", "15.0"]})
    result = normalize_numeric(df, "Rainfall(mm)")
    assert result["Rainfall_norm"].iloc[0] == pytest.approx(12.5)


def test_normalize_numeric_adds_rainfall_norm_column() -> None:
    """Verify that a Rainfall_norm column is added to the returned DataFrame."""
    df = pd.DataFrame({"Rainfall(mm)": ["10.0"]})
    result = normalize_numeric(df, "Rainfall(mm)")
    assert "Rainfall_norm" in result.columns


def test_normalize_numeric_does_not_mutate_input() -> None:
    """Verify that the original DataFrame is not modified."""
    df = pd.DataFrame({"Rainfall(mm)": ["10.0"]})
    _ = normalize_numeric(df, "Rainfall(mm)")
    assert "Rainfall_norm" not in df.columns


# ---------------------------------------------------------------------------
# deduplicate
# ---------------------------------------------------------------------------


def test_deduplicate_removes_duplicate_rows() -> None:
    """Verify that duplicate rows are removed based on the given subset."""
    df = pd.DataFrame(
        {
            "Region": ["North", "North", "South"],
            "Date": ["2024-01-01", "2024-01-01", "2024-01-01"],
            "Value": [10.0, 10.0, 20.0],
        }
    )
    result = deduplicate(df, subset=["Region", "Date"])
    assert len(result) == 2


def test_deduplicate_keeps_first_occurrence() -> None:
    """Verify that the first occurrence is kept when deduplicating."""
    df = pd.DataFrame(
        {
            "Region": ["North", "North"],
            "Value": [10.0, 99.0],
        }
    )
    result = deduplicate(df, subset=["Region"])
    assert result["Value"].iloc[0] == pytest.approx(10.0)


def test_deduplicate_no_duplicates_unchanged() -> None:
    """Verify that a DataFrame without duplicates is returned unchanged."""
    df = pd.DataFrame({"Region": ["North", "South"], "Value": [1.0, 2.0]})
    result = deduplicate(df, subset=["Region"])
    assert len(result) == 2


def test_deduplicate_does_not_mutate_input() -> None:
    """Verify that the original DataFrame is not modified."""
    df = pd.DataFrame({"Region": ["North", "North"]})
    _ = deduplicate(df, subset=["Region"])
    assert len(df) == 2
