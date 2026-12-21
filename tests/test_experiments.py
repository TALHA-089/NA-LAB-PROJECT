import numpy as np

from src.experiments import coarse_grid_test

YEARS = 1950.0 + 10.0 * np.arange(8)


def cubic(x):
    s = (x - 1950.0) / 10.0
    return 2 * s ** 3 - 3 * s ** 2 + s + 500


def test_shape_and_targets():
    df = coarse_grid_test(YEARS, cubic(YEARS))
    assert sorted(df["year"].unique()) == [1960, 1980, 2000, 2020]
    assert len(df) == 4 * 3 * 2                       # 4 targets x degrees 1..3 x 2 methods
    assert {"year", "method", "degree", "inside_window", "estimate",
            "true", "error", "abs_error", "pct_error"} <= set(df.columns)


def test_degree_three_is_exact_for_a_cubic():
    df = coarse_grid_test(YEARS, cubic(YEARS))
    full = df[df["degree"] == 3]
    assert np.allclose(full["error"], 0.0, atol=1e-8)


def test_true_values_come_from_the_data():
    pop = cubic(YEARS)
    df = coarse_grid_test(YEARS, pop)
    row = df[(df["year"] == 1980)].iloc[0]
    assert row["true"] == pop[3]


def test_inside_window_flag():
    df = coarse_grid_test(YEARS, cubic(YEARS))
    pick = lambda m: df[(df["year"] == 1960) & (df["method"] == m) & (df["degree"] == 1)].iloc[0]
    assert pick("forward")["inside_window"]            # 1950..1970 contains 1960
    assert not pick("backward")["inside_window"]       # 1990..2010 does not
