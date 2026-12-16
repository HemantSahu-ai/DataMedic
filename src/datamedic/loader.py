from pathlib import Path

import pandas as pd


def load_data(path):
    """Read a CSV, Excel or JSON file into a DataFrame."""
    p = Path(path)

    if not p.exists():
        raise FileNotFoundError(f"File not found: {path}")

    ext = p.suffix.lower()

    if ext == ".csv":
        return pd.read_csv(p)
    elif ext in (".xlsx", ".xls"):
        return pd.read_excel(p)
    elif ext == ".json":
        return pd.read_json(p)
    else:
        raise ValueError(f"Unsupported file type: {ext}")
