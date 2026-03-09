"""Visualization functions for cleaned rainfall data.

This module provides plotting utilities for visualizing rainfall
time-series data, grouped by region, after cleaning.
"""
from __future__ import annotations

import logging
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

logger = logging.getLogger(__name__)


def plot_rainfall(
    df: pd.DataFrame,
    output_path: Path | None = None,
) -> None:
    """Plot rainfall over time, grouped by region.

    Creates a line plot with one line per region and a circular marker
    at each data point. If an output path is provided the figure is
    saved to disk; otherwise plt.show() is called.

    Args:
        df: Cleaned DataFrame with columns 'Date', 'Region', and
            'Rainfall(mm)'.
        output_path: If provided, saves the figure to this path at
            160 DPI and creates any missing parent directories.
            If None, displays the figure interactively via plt.show().
    """
    fig, ax = plt.subplots(figsize=(7, 4))
    for region, sub in df.groupby("Region"):
        ax.plot(sub["Date"], sub["Rainfall(mm)"], marker="o", label=region)
    ax.set_title("Rainfall Over Time (cleaned)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Rainfall (mm)")
    ax.legend()
    fig.tight_layout()

    if output_path is not None:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(output_path, dpi=160)
        logger.info("Saved plot to %s", output_path)
    else:
        plt.show()

    plt.close(fig)
