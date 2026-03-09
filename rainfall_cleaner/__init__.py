"""rainfall_cleaner: a production-ready package for cleaning rainfall CSV data.

This package exposes a single high-level entry point, ``clean_rainfall``,
which runs the full load → clean → save pipeline and returns the tidy
DataFrame.

Example::

    from pathlib import Path
    from rainfall_cleaner import clean_rainfall

    df = clean_rainfall(
        input_path=Path("data/messy_rainfall.csv"),
        output_dir=Path("results/"),
    )
    print(df)
"""
from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from rainfall_cleaner.cleaning import (
    clean_text_columns,
    deduplicate,
    normalize_numeric,
    parse_dates,
)
from rainfall_cleaner.io import load_raw, save_cleaned, save_summary

__all__ = ["clean_rainfall"]

logger = logging.getLogger(__name__)


def clean_rainfall(input_path: Path, output_dir: Path) -> pd.DataFrame:
    """Full pipeline: load -> clean -> save. Returns the cleaned DataFrame.

    Runs the following steps in order:

    1. Load raw CSV from ``input_path``.
    2. Strip whitespace and title-case string columns.
    3. Parse the ``Date`` column; drop rows with unparseable dates.
    4. Normalise ``Rainfall(mm)``: fix decimal separators, impute NaN with median.
    5. Remove duplicate ``(Date, Region)`` pairs.
    6. Select and rename final columns; sort by date then region.
    7. Write ``cleaned_rainfall.csv`` and ``summary.txt`` to ``output_dir``.

    Args:
        input_path: Path to the raw messy rainfall CSV file.
        output_dir: Directory where ``cleaned_rainfall.csv`` and
            ``summary.txt`` will be written. Created automatically if
            it does not exist.

    Returns:
        Cleaned DataFrame with columns: ``Date``, ``Region``,
        ``Rainfall(mm)``.
    """
    input_path = Path(input_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    logger.info("Loading raw data from %s", input_path)
    df = load_raw(input_path)

    logger.info("Cleaning text columns")
    df = clean_text_columns(df)

    logger.info("Parsing dates")
    df = parse_dates(df, "Date")

    logger.info("Normalizing numeric column")
    df = normalize_numeric(df, "Rainfall(mm)")

    logger.info("Deduplicating on (Date_parsed, Region)")
    df = deduplicate(df, ["Date_parsed", "Region"])

    # Select final columns and tidy up
    clean = df.loc[:, ["Date_parsed", "Region", "Rainfall_norm"]].rename(
        columns={"Date_parsed": "Date", "Rainfall_norm": "Rainfall(mm)"}
    )
    clean = clean.sort_values(["Date", "Region"]).reset_index(drop=True)

    logger.info("Saving outputs to %s", output_dir)
    save_cleaned(clean, output_dir / "cleaned_rainfall.csv")
    save_summary(clean, output_dir / "summary.txt")

    logger.info("Pipeline complete — %d rows in output.", len(clean))
    return clean
