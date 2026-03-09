"""Core cleaning functions for the rainfall dataset.

This module provides functions for text cleaning, date parsing,
numeric normalization, and deduplication of rainfall DataFrames.
"""
from __future__ import annotations

import logging

import pandas as pd

logger = logging.getLogger(__name__)


def clean_text_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Strip whitespace and standardize casing in text columns.

    Strips leading/trailing whitespace from all object-dtype columns.
    Title-cases the 'Region' column if present.

    Args:
        df: Input DataFrame with raw string columns.

    Returns:
        DataFrame with cleaned text columns.
    """
    result = df.copy()
    obj_cols = result.select_dtypes(include="object").columns
    for col in obj_cols:
        result[col] = result[col].astype(str).str.strip()
    if "Region" in result.columns:
        result["Region"] = result["Region"].str.title()
    return result


def parse_dates(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Parse a date column and drop rows with invalid dates.

    Uses pd.to_datetime with errors='coerce' to convert unparseable
    values to NaT, then drops those rows. Adds a 'Date_parsed' column
    to the returned DataFrame.

    Args:
        df: Input DataFrame containing the date column.
        col: Name of the column to parse as dates.

    Returns:
        DataFrame with a new 'Date_parsed' column added and all rows
        with invalid dates removed.

    Raises:
        KeyError: If the specified column does not exist in the DataFrame.
    """
    result = df.copy()
    result["Date_parsed"] = pd.to_datetime(result[col], errors="coerce")
    before = len(result)
    result = result[result["Date_parsed"].notna()].copy()
    after = len(result)
    logger.info("Dropped %d rows with invalid dates.", before - after)
    return result


def normalize_numeric(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Normalize a numeric column with European decimal formatting and impute NaNs.

    Converts comma decimal separators to dots, strips spaces, parses to
    numeric, then fills any remaining NaN with the column median. Adds a
    'Rainfall_norm' column to the returned DataFrame.

    Args:
        df: Input DataFrame containing the column to normalize.
        col: Name of the column to normalize.

    Returns:
        DataFrame with a new 'Rainfall_norm' column containing cleaned
        numeric values with NaNs imputed by column median.

    Raises:
        KeyError: If the specified column does not exist in the DataFrame.
    """
    result = df.copy()
    normalized = (
        result[col]
        .astype(str)
        .str.replace(",", ".", regex=False)
        .str.replace(" ", "", regex=False)
    )
    numeric_vals = pd.to_numeric(normalized, errors="coerce")
    median_val = numeric_vals.median(skipna=True)
    result["Rainfall_norm"] = numeric_vals.fillna(median_val)
    return result


def deduplicate(df: pd.DataFrame, subset: list[str]) -> pd.DataFrame:
    """Remove duplicate rows based on a subset of columns.

    Keeps the first occurrence of each duplicated combination of values
    in the specified subset columns.

    Args:
        df: Input DataFrame potentially containing duplicates.
        subset: List of column names to consider for identifying duplicates.

    Returns:
        DataFrame with duplicate rows removed, preserving the original index.

    Raises:
        KeyError: If any column in subset does not exist in the DataFrame.
    """
    result = df.drop_duplicates(subset=subset)
    logger.info(
        "Removed %d duplicate rows (kept first).", len(df) - len(result)
    )
    return result
