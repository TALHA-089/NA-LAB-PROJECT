import numpy as np
import pytest

from src.newton import newton_backward, newton_forward

X = 1950.0 + 10.0 * np.arange(8)          # 1950, 1960, ..., 2020


def cubic(x):
    s = (x - 1950.0) / 10.0
    return 2 * s ** 3 - 3 * s ** 2 + s + 5


def test_forward_reproduces_cubic_exactly():
    xs = np.array([1955.0, 1987.0, 2013.5])
    assert np.allclose(newton_forward(X, cubic(X), xs, start=0, degree=3), cubic(xs))


def test_backward_reproduces_cubic_exactly():
    xs = np.array([1955.0, 1987.0, 2013.5, 2021.0])   # 2021 is an extrapolation
    assert np.allclose(newton_backward(X, cubic(X), xs, end=7, degree=3), cubic(xs))


def test_both_formulas_return_node_values():
    y = np.array([151, 179, 203, 226, 249, 281, 309, 331], dtype=float)
    assert np.allclose(newton_forward(X, y, X), y)
    assert np.allclose(newton_backward(X, y, X), y)


def test_full_window_forward_equals_backward_equals_polyfit():
    y = np.random.default_rng(0).uniform(100, 400, size=8)
    xs = np.array([1955.0, 1995.0, 2015.0])
    s_nodes, s = (X - 1950) / 10, (xs - 1950) / 10
    expected = np.polyval(np.polyfit(s_nodes, y, 7), s)
    assert np.allclose(newton_forward(X, y, xs), expected)
    assert np.allclose(newton_backward(X, y, xs), expected)


def test_unequal_spacing_is_rejected():
    x = np.array([1951.0, 1961.0, 1972.0, 1981.0])
    with pytest.raises(ValueError):
        newton_forward(x, np.arange(4.0), 1965.0)


def test_window_outside_table_is_rejected():
    with pytest.raises(ValueError):
        newton_forward(X, cubic(X), 1955.0, start=6, degree=3)
    with pytest.raises(ValueError):
        newton_backward(X, cubic(X), 2015.0, end=2, degree=3)
