# rainfall-cleaner

A production-ready Python package that transforms a messy rainfall CSV into a
clean, analysis-ready dataset.

## Features

- Strips whitespace and standardises casing in text columns
- Parses heterogeneous date formats; drops unparseable rows
- Normalises numeric columns (comma decimal separators, NaN imputation)
- Removes duplicate records
- Saves cleaned CSV and descriptive statistics to disk
- Optional rainfall line-plot visualisation

## Installation

```bash
# From the repo root
pip install -e .

# With development tools (pytest)
pip install -e ".[dev]"
```

Requires Python ≥ 3.9.

## Quick start

```python
from pathlib import Path
from rainfall_cleaner import clean_rainfall

df = clean_rainfall(
    input_path=Path("data/messy_rainfall.csv"),
    output_dir=Path("results/"),
)
print(df)
```

The function returns a tidy `DataFrame` with columns `Date`, `Region`, and
`Rainfall(mm)`. It also writes:

| File | Content |
|------|---------|
| `results/cleaned_rainfall.csv` | The cleaned dataset |
| `results/summary.txt` | `DataFrame.describe()` statistics |

## API reference

### `rainfall_cleaner.clean_rainfall(input_path, output_dir)`

Full pipeline: load → clean → save.

| Parameter | Type | Description |
|-----------|------|-------------|
| `input_path` | `pathlib.Path` | Path to the raw messy rainfall CSV |
| `output_dir` | `pathlib.Path` | Directory for output files (created if absent) |

**Returns:** cleaned `pd.DataFrame` with columns `Date`, `Region`, `Rainfall(mm)`.

---

### `rainfall_cleaner.cleaning`

| Function | Signature | Description |
|----------|-----------|-------------|
| `clean_text_columns` | `(df) → DataFrame` | Strip whitespace; title-case Region |
| `parse_dates` | `(df, col) → DataFrame` | Parse dates; drop invalid rows |
| `normalize_numeric` | `(df, col) → DataFrame` | Fix decimal separators; impute NaN with median |
| `deduplicate` | `(df, subset) → DataFrame` | Remove duplicate rows |

### `rainfall_cleaner.io`

| Function | Signature | Description |
|----------|-----------|-------------|
| `load_raw` | `(path) → DataFrame` | Read a CSV file |
| `save_cleaned` | `(df, path)` | Write DataFrame to CSV |
| `save_summary` | `(df, path)` | Write `describe()` to a text file |

### `rainfall_cleaner.plotting`

| Function | Signature | Description |
|----------|-----------|-------------|
| `plot_rainfall` | `(df, output_path=None)` | Line plot of rainfall by region; saves to file or shows interactively |

## Running tests

```bash
.venv/bin/python -m pytest tests/ -v
```

## License

MIT
