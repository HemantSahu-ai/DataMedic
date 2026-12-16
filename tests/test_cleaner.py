import pandas as pd

from datamedic.cleaner import (
    clean_column_names,
    handle_missing,
    handle_outliers,
    remove_duplicates,
)


def test_clean_column_names():
    df = pd.DataFrame(columns=[" Joined Date ", "Age"])
    assert list(clean_column_names(df).columns) == ["joined_date", "age"]


def test_remove_duplicates():
    df = pd.DataFrame({"a": [1, 1, 2]})
    assert len(remove_duplicates(df)) == 2


def test_handle_missing_numeric_uses_median():
    df = pd.DataFrame({"a": [1.0, None, 3.0]})
    assert handle_missing(df)["a"].tolist() == [1.0, 2.0, 3.0]


def test_handle_outliers_caps_big_value():
    df = pd.DataFrame({"a": [10, 11, 12, 13, 1000]})
    assert handle_outliers(df)["a"].max() < 1000
