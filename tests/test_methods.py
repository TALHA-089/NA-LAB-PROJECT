import numpy as np
import pandas as pd
import pytest

from src.data_loader import load_official_estimates
from src.differences import difference_table, difference_table_frame
from src.error_analysis import (backward_next_term, error_metrics, forward_next_term,
                                remainder_heuristic)
from src.exponential import fit_exponential
from src.newton import newton_backward, newton_forward
from src.spline import spline_estimate

X = 1950.0 + 10.0 * np.arange(8)


def test_difference_table_matches_numpy_diff():
    y = np.random.default_rng(3).uniform(1e8, 4e8, size=8)
    table = difference_table(y)
    for k in range(8):
        assert np.allclose(table[k], np.diff(y, n=k), rtol=0, atol=1e-6)


def test_difference_table_rejects_bad_input():
    with pytest.raises(ValueError):
        difference_table([])
    with pytest.raises(ValueError):
        difference_table([1.0, np.nan, 3.0])


def test_difference_table_frame_shape():
    df = difference_table_frame(X, X ** 2)
    assert df.shape == (8, 9)
    assert df.iloc[:, 1:].notna().sum().tolist() == [8, 7, 6, 5, 4, 3, 2, 1]
    with pytest.raises(ValueError):
        difference_table_frame(np.array([0.0, 1.0, 3.0]), np.zeros(3))


def test_spline_interpolates_and_reproduces_a_cubic():
    y = 2 * ((X - 1950) / 10) ** 3 + 5
    assert np.allclose(spline_estimate(X, y, X), y)
    # not-a-knot spline reproduces any cubic exactly, also when extrapolating
    xs = np.array([1955.0, 2021.25])
    assert np.allclose(spline_estimate(X, y, xs), 2 * ((xs - 1950) / 10) ** 3 + 5)


def test_exponential_fit_recovers_known_parameters():
    y = 150e6 * np.exp(0.012 * (X - 1950))
    fit = fit_exponential(X, y)
    assert fit.A == pytest.approx(150e6, rel=1e-10)
    assert fit.k == pytest.approx(0.012, rel=1e-10)
    assert fit.doubling_time == pytest.approx(np.log(2) / 0.012)
    with pytest.raises(ValueError):
        fit_exponential(X, -y)


def test_error_metrics_values():
    m = error_metrics([110, 90], [100, 100])
    assert m["MAE"] == 10 and m["RMSE"] == 10 and m["MAPE_pct"] == 10
    assert m["mean_signed_error"] == 0


def test_next_term_equals_difference_of_consecutive_degrees():
    y = np.random.default_rng(4).uniform(1e8, 4e8, size=8)
    x = 1963.0
    for m in range(1, 7):
        nxt = forward_next_term(X, y, x, 0, m)
        diff = newton_forward(X, y, x, 0, m + 1) - newton_forward(X, y, x, 0, m)
        assert nxt == pytest.approx(diff, rel=1e-9)
        nxtb = backward_next_term(X, y, 2023.0, 7, m)
        diffb = newton_backward(X, y, 2023.0, 7, m + 1) - newton_backward(X, y, 2023.0, 7, m)
        assert nxtb == pytest.approx(diffb, rel=1e-9)


def test_no_truncation_estimate_for_degree_seven():
    y = np.arange(8.0) ** 3
    assert np.isnan(forward_next_term(X, y, 1955.0, 0, 7))
    assert np.isnan(backward_next_term(X, y, 2021.0, 7, 7))
    assert np.isnan(remainder_heuristic(X, y, 1955.0, X, 7))


def test_official_estimates_file():
    df = load_official_estimates()
    assert df["year"].tolist() == list(range(1950, 2026))
    assert (df["reference_date"].str.endswith("-07-01")).all()
    assert df["population"].is_monotonic_increasing
    assert set(df.loc[df["year"] <= 1979, "universe"]) == {"resident_plus_armed_forces_overseas"}
    assert set(df.loc[df["year"] >= 1980, "universe"]) == {"resident"}
    # spot checks against the original Census Bureau files
    pop = df.set_index("year")["population"]
    assert pop[2010] == 309378227 and pop[2025] == 341784857 and pop[1999] == 279040168


def test_official_loader_rejects_missing_columns(tmp_path):
    f = tmp_path / "o.csv"
    f.write_text("year,population\n2000,1\n")
    with pytest.raises(ValueError):
        load_official_estimates(f)
