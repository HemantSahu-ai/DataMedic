def analyze(df):
    """Return basic statistics for a cleaned DataFrame."""
    numeric = df.select_dtypes(include="number")
    categorical = df.select_dtypes(exclude="number")

    result = {
        "summary": numeric.describe().round(2),
        "correlation": numeric.corr().round(2) if numeric.shape[1] > 1 else None,
        "top_categories": {},
    }

    for col in categorical.columns:
        result["top_categories"][col] = df[col].value_counts().head(5).to_dict()

    return result
