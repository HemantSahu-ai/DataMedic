def profile(df):
    """Return a dictionary describing the DataFrame."""
    columns = {}

    for col in df.columns:
        columns[col] = {
            "dtype": str(df[col].dtype),
            "missing": int(df[col].isna().sum()),
            "missing_pct": round(df[col].isna().mean() * 100, 2),
            "unique": int(df[col].nunique()),
        }

    return {
        "rows": df.shape[0],
        "cols": df.shape[1],
        "duplicates": int(df.duplicated().sum()),
        "columns": columns,
    }


def print_profile(info):
    """Print a profile dictionary in a readable way."""
    print(f"Rows: {info['rows']}  Columns: {info['cols']}  Duplicates: {info['duplicates']}")
    print("-" * 60)
    for name, details in info["columns"].items():
        print(
            f"{name:<15} {details['dtype']:<15} "
            f"missing={details['missing']} ({details['missing_pct']}%)  "
            f"unique={details['unique']}"
        )
