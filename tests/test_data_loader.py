import numpy as np
import pytest

from src.data_loader import load_census


def test_real_census_file_loads():
    years, population = load_census()
    assert np.array_equal(years, 1950 + 10 * np.arange(8))
    assert population[0] == 151325798      # 1950 count
    assert population[-1] == 331449281     # 2020 count
    assert np.all(np.diff(population) > 0)


def test_blank_value_is_rejected(tmp_path):
    f = tmp_path / "census.csv"
    f.write_text("year,population\n1950,100\n1960,\n1970,300\n")
    with pytest.raises(ValueError):
        load_census(f)


def test_unequal_years_are_rejected(tmp_path):
    f = tmp_path / "census.csv"
    f.write_text("year,population\n1950,100\n1960,200\n1972,300\n")
    with pytest.raises(ValueError):
        load_census(f)
