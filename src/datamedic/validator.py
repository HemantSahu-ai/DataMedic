import pandas as pd


def validate(df, rules=None):
    """Check the data against simple rules and return a list of issues.

    rules example:
        {
            "required_columns": ["name", "age"],
            "ranges": {"age": (0, 120)},
        }
    """
    rules = rules or {}
    issues = []

    if df.empty:
        issues.append("DataFrame is empty")
        return issues

    for col in rules.get("required_columns", []):
        if col not in df.columns:
            issues.append(f"Missing required column: {col}")

    for col, (low, high) in rules.get("ranges", {}).items():
        if col not in df.columns:
            continue
        values = pd.to_numeric(df[col], errors="coerce")
        bad = int(((values < low) | (values > high)).sum())
        if bad > 0:
            issues.append(f"Column '{col}' has {bad} value(s) outside {low}-{high}")

    return issues
