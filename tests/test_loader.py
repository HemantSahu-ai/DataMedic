import pytest

from datamedic.loader import load_data


def test_load_csv(tmp_path):
    f = tmp_path / "a.csv"
    f.write_text("x,y\n1,2\n3,4\n")
    df = load_data(f)
    assert df.shape == (2, 2)


def test_missing_file():
    with pytest.raises(FileNotFoundError):
        load_data("does_not_exist.csv")


def test_unsupported_type(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("hello")
    with pytest.raises(ValueError):
        load_data(f)
