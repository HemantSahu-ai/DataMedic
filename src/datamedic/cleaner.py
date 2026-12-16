import pandas as pd


def clean_column_names(df):
    """' Joined Date ' -> 'joined_date'"""
    df = df.copy()
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(r"\s+", "_", regex=True)
    )
    return df


def standardize_text(df):
    """Strip spaces and lowercase all text columns."""
    df = df.copy()
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].str.strip().str.lower()
    return df


def remove_duplicates(df):
    return df.drop_duplicates().reset_index(drop=True)


def fix_dtypes(df):
    """Convert text columns to numbers or dates when most values fit."""
    df = df.copy()

    for col in df.select_dtypes(include=["object", "string"]).columns:
        non_null = df[col].notna().sum()
        if non_null == 0:
            continue

        # try numbers first
        as_number = pd.to_numeric(df[col], errors="coerce")
        if as_number.notna().sum() / non_null >= 0.7:
            df[col] = as_number
            continue

        # then dates
        if "date" in col:
            as_date = pd.to_datetime(
                df[col], errors="coerce", format="mixed", dayfirst=True
            )
            if as_date.notna().sum() / non_null >= 0.7:
                df[col] = as_date

    return df


def handle_missing(df, drop_threshold=0.6):
    """Drop mostly-empty columns, fill the rest."""
    df = df.copy()

    for col in df.columns:
        missing_ratio = df[col].isna().mean()

        if missing_ratio == 0:
            continue

        if missing_ratio > drop_threshold:
            df = df.drop(columns=col)
        elif pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].fillna(df[col].median())
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            continue  # leave missing dates as they are
        else:
            df[col] = df[col].fillna(df[col].mode()[0])

    return df


def handle_outliers(df):
    """Cap numeric outliers using the IQR rule."""
    df = df.copy()

    for col in df.select_dtypes(include="number").columns:
        q1 = df[col].quantile(0.25)
        q3 = df[col].quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        df[col] = df[col].clip(lower, upper)

    return df


def clean_all(df):
    """Run every cleaning step. Returns (clean_df, log)."""
    log = []

    steps = [
        ("Cleaned column names", clean_column_names),
        ("Standardized text", standardize_text),
        ("Removed duplicates", remove_duplicates),
        ("Fixed data types", fix_dtypes),
        ("Capped outliers", handle_outliers),
        ("Handled missing values", handle_missing),
    ]

    for message, step in steps:
        before_rows, before_cols = df.shape
        before_missing = int(df.isna().sum().sum())
        before_dtypes = df.dtypes.astype(str).to_dict()

        df = step(df)

        notes = []
        if df.shape[0] != before_rows:
            notes.append(f"rows {before_rows} -> {df.shape[0]}")
        if df.shape[1] != before_cols:
            notes.append(f"columns {before_cols} -> {df.shape[1]}")
        after_missing = int(df.isna().sum().sum())
        if after_missing != before_missing:
            notes.append(f"missing {before_missing} -> {after_missing}")
        if list(df.columns) == list(before_dtypes) and df.dtypes.astype(str).to_dict() != before_dtypes:
            notes.append("types changed")

        log.append(message + (" (" + ", ".join(notes) + ")" if notes else ""))

    return df, log
