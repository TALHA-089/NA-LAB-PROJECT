import numpy as np
import pytest

from src.data_loader import load_census, load_official_estimates
from src.experiments import (annual_estimates, coarse_grid_test, comparison_metrics,
                             extrapolation_study, official_comparison)


@pytest.fixture(scope="module")
def data():
    years, pop = load_census()
    return years, pop, load_official_estimates()


def test_annual_estimates_keep_census_counts(data):
    years, pop, _ = data
    df = annual_estimates(years, pop)
    assert df["year"].tolist() == list(range(1950, 2021))
    census = df[df["value_type"] == "census count"]
    assert census["year"].tolist() == list(range(1950, 2021, 10))
    assert np.allclose(census["population"], pop)
    assert np.allclose(census["newton_estimate"], pop, rtol=1e-12)
    assert np.allclose(census["newton_degree7_estimate"], pop, rtol=1e-12)


def test_coarse_grid_task_labels(data):
    years, pop, _ = data
    df = coarse_grid_test(years, pop)
    labels = df.groupby("year")["task"].first().to_dict()
    assert labels == {1960: "interpolation", 1980: "interpolation",
                      2000: "interpolation", 2020: "extrapolation"}


def test_official_comparison_uses_only_non_census_years(data):
    years, pop, official = data
    df = official_comparison(years, pop, official, degrees=[3])
    assert not set(df["year"]) & set(range(1950, 2021, 10))
    assert df["year"].min() == 1951 and df["year"].max() == 2019
    m = comparison_metrics(df)
    assert (m["MAE"] > 0).all()


def test_extrapolation_targets_and_t(data):
    years, pop, official = data
    df = extrapolation_study(years, pop, official)
    newton = df[df["method"] == "Newton backward"]
    assert sorted(newton["target_year"].unique()) == [2021, 2023, 2025]
    assert sorted(newton["degree"].unique()) == list(range(1, 8))
    assert np.allclose(sorted(newton["t"].unique()), [0.125, 0.325, 0.525])


def test_local_window_coarse_grid(data):
    from src.experiments import coarse_grid_local_windows
    years, pop, _ = data
    df = coarse_grid_local_windows(years, pop)
    interp = df[df["task"] == "interpolation"]
    assert interp["target_inside_window"].all()
    # forward and backward on the same window are the same polynomial
    assert np.allclose(interp["forward_estimate"], interp["backward_estimate"], rtol=1e-12)
    windows = df.groupby(["year", "degree"])["window"].apply(sorted).to_dict()
    assert windows[(1960, 1)] == ["1950-1970"]
    assert windows[(1980, 2)] == ["1950-1990", "1970-2010"]
    assert windows[(2000, 2)] == ["1970-2010"]
    assert windows[(2020, 1)] == ["1990-2010"]
    assert set(df.loc[df["year"] == 2020, "task"]) == {"extrapolation"}
    assert not df.loc[df["year"] == 2020, "target_inside_window"].any()
