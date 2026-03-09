"""Input/output functions for loading and saving rainfall data.

This module provides functions for reading raw CSV files and writing
cleaned data and descriptive summary statistics to disk.
"""
from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


def load_raw(path: Path) -> pd.DataFrame:
    """Load a raw rainfall CSV file into a DataFrame.

    Args:
        path: Path to the CSV file to load.

    Returns:
        DataFrame containing all rows and columns from the CSV file.

    Raises:
        FileNotFoundError: If no file exists at the given path.
    """
    path = Path(path)
    logger.info("Loading CSV from %s", path)
    return pd.read_csv(path)


def save_cleaned(df: pd.DataFrame, path: Path) -> None:
    """Save a cleaned DataFrame to a CSV file.

    Creates any missing parent directories automatically.

    Args:
        df: Cleaned DataFrame to save.
        path: Destination file path for the CSV output.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    logger.info("Saved cleaned CSV to %s", path)


def save_summary(df: pd.DataFrame, path: Path) -> None:
    """Save descriptive statistics of a DataFrame to a plain-text file.

    Writes the output of DataFrame.describe(include='all') to a UTF-8
    encoded text file. Creates any missing parent directories automatically.

    Args:
        df: DataFrame to summarize.
        path: Destination file path for the summary text output.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    summary = df.describe(include="all").to_string()
    path.write_text(summary, encoding="utf-8")
    logger.info("Saved summary to %s", path)
