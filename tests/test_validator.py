import pandas as pd

from datamedic.validator import validate


def test_empty_dataframe():
    assert validate(pd.DataFrame()) == ["DataFrame is empty"]


def test_missing_required_column():
    df = pd.DataFrame({"a": [1]})
    issues = validate(df, {"required_columns": ["b"]})
    assert "Missing required column: b" in issues


def test_range_check():
    df = pd.DataFrame({"age": [20, 230]})
    issues = validate(df, {"ranges": {"age": (0, 120)}})
    assert len(issues) == 1
