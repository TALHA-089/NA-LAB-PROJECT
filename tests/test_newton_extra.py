"""Extra checks of the Newton formulas: low-degree exactness, windows, degrees, edge cases.

Tolerance choice: population-sized values (~1e8 to 1e9) carry about 16 significant
digits in float64, so a relative tolerance of 1e-9 leaves a wide safety margin while
still catching any wrong coefficient (which would give errors of order 1e-3 or more).
"""
import numpy as np
import pytest

from src.newton import local_window, newton_backward, newton_forward, newton_local

X = 1950.0 + 10.0 * np.arange(8)
RTOL = 1e-9


def poly(coeffs):
    def f(x):
        s = (np.asarray(x, dtype=float) - 1950.0) / 10.0
        return sum(c * s ** k for k, c in enumerate(coeffs))
    return f


@pytest.mark.parametrize("coeffs,degree", [([150e6, 25e6], 1),
                                           ([150e6, 25e6, -4e5], 2),
                                           ([150e6, 25e6, -4e5, 3e4], 3)])
def test_degree_m_is_exact_for_degree_m_polynomial(coeffs, degree):
    f = poly(coeffs)
    xs = np.array([1950.0, 1957.3, 1984.25, 2019.0, 2021.25, 2025.25])
    for start in range(0, 8 - degree):
        assert np.allclose(newton_forward(X, f(X), xs, start=start, degree=degree), f(xs), rtol=RTOL)
    for end in range(degree, 8):
        assert np.allclose(newton_backward(X, f(X), xs, end=end, degree=degree), f(xs), rtol=RTOL)


def test_lower_degree_is_not_exact_for_a_quadratic():
    f = poly([0.0, 0.0, 1.0])
    est = newton_forward(X, f(X), 1955.0, start=0, degree=1)
    assert est == pytest.approx(0.5)          # straight line between (0,0) and (1,1) at s = 0.5
    assert f(1955.0) == pytest.approx(0.25)


def test_forward_and_backward_agree_on_the_same_window():
    y = np.random.default_rng(1).uniform(1e8, 4e8, size=8)
    xs = np.linspace(1950, 2025, 31)
    for degree in range(1, 8):
        for start in range(0, 8 - degree):
            f = newton_forward(X, y, xs, start=start, degree=degree)
            b = newton_backward(X, y, xs, end=start + degree, degree=degree)
            assert np.allclose(f, b, rtol=RTOL)


def test_matches_numpy_polyfit_on_each_window():
    y = np.random.default_rng(2).uniform(1e8, 4e8, size=8)
    xs = np.array([1953.0, 1988.0, 2016.0])
    for degree in range(1, 8):
        nodes = slice(0, degree + 1)
        s_nodes, s = (X[nodes] - 1950) / 10, (xs - 1950) / 10
        expected = np.polyval(np.polyfit(s_nodes, y[nodes], degree), s)
        assert np.allclose(newton_forward(X, y, xs, start=0, degree=degree), expected, rtol=1e-7)


def test_degree_zero_returns_the_anchor_value():
    y = np.arange(8.0) + 10
    assert newton_forward(X, y, 1987.0, start=3, degree=0) == 13
    assert newton_backward(X, y, 1987.0, end=5, degree=0) == 15


def test_scalar_and_array_inputs():
    y = np.arange(8.0) ** 2
    assert np.ndim(newton_forward(X, y, 1955.0)) == 0
    assert newton_forward(X, y, np.array([1955.0, 1965.0])).shape == (2,)


def test_invalid_inputs_are_rejected():
    with pytest.raises(ValueError):
        newton_forward(X, np.arange(7.0), 1955.0)          # length mismatch
    with pytest.raises(ValueError):
        newton_forward(X[:1], np.arange(1.0), 1955.0)      # one node only
    with pytest.raises(ValueError):
        newton_forward(X[::-1], np.arange(8.0), 1955.0)    # decreasing nodes
    with pytest.raises(ValueError):
        newton_backward(X, np.arange(8.0), 1955.0, end=8)  # end past the table


def test_local_window_stays_inside_table_and_centres():
    assert local_window(8, 0.1, 3) == 0
    assert local_window(8, 3.5, 3) == 2      # interval 3-4, window 2..5
    assert local_window(8, 6.9, 3) == 4      # last window 4..7
    assert local_window(8, 7.5, 3) == 4      # beyond the end: still the last window
    with pytest.raises(ValueError):
        local_window(8, 1.0, 8)


def test_newton_local_reproduces_nodes_and_switches_formula():
    y = np.array([151, 179, 203, 226, 249, 281, 309, 331], dtype=float)
    values, formula, _ = newton_local(X, y, X, 3)
    assert np.allclose(values, y)
    assert formula[0] == "forward" and formula[-1] == "backward"
