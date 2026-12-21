"""Cubic spline comparison method (SciPy).

Boundary condition: "not-a-knot" (SciPy's default). With 8 knots this makes the
third derivative continuous at the second and second-to-last knots, so the first
and last two intervals share one cubic. A natural spline (zero second derivative at
the ends) is also offered for comparison.

Extrapolation: beyond the last knot the spline simply continues the cubic piece of
the last interval (extrapolate=True). That is a convenience, not a forecasting model.
"""
import numpy as np
from scipy.interpolate import CubicSpline


def fit_spline(x_nodes, y_nodes, bc_type="not-a-knot"):
    """Return a SciPy CubicSpline through the nodes that extrapolates with its end pieces."""
    x_nodes = np.asarray(x_nodes, dtype=float)
    y_nodes = np.asarray(y_nodes, dtype=float)
    if len(x_nodes) < 4 and bc_type == "not-a-knot":
        raise ValueError("a not-a-knot cubic spline needs at least 4 nodes")
    return CubicSpline(x_nodes, y_nodes, bc_type=bc_type, extrapolate=True)


def spline_estimate(x_nodes, y_nodes, x, bc_type="not-a-knot"):
    """Evaluate the cubic spline through the nodes at x."""
    return fit_spline(x_nodes, y_nodes, bc_type)(np.asarray(x, dtype=float))
