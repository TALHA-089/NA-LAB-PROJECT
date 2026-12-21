"""Error metrics and truncation-error estimates for the Newton polynomials."""
from math import factorial

import numpy as np

from src.differences import difference_table


def error_metrics(estimates, reference):
    """Return MAE, RMSE (persons) and MAPE, max abs % error (percent) for paired arrays."""
    est = np.asarray(estimates, dtype=float)
    ref = np.asarray(reference, dtype=float)
    if est.shape != ref.shape or est.size == 0:
        raise ValueError("estimates and reference must be non-empty and the same shape")
    err = est - ref
    pct = 100.0 * np.abs(err) / np.abs(ref)
    return {
        "n": int(est.size),
        "mean_signed_error": float(np.mean(err)),
        "MAE": float(np.mean(np.abs(err))),
        "RMSE": float(np.sqrt(np.mean(err ** 2))),
        "MAPE_pct": float(np.mean(pct)),
        "max_abs_pct_error": float(np.max(pct)),
    }


def forward_next_term(x_nodes, y_nodes, x, start, degree):
    """Next term of the forward series after degree m = `degree`:

        s(s-1)...(s-m) / (m+1)!  *  D^(m+1) y_start,   s = (x - x_start)/h.

    Returns NaN when the table has no (m+1)-th difference at `start`.
    """
    x_nodes = np.asarray(x_nodes, dtype=float)
    h = x_nodes[1] - x_nodes[0]
    table = difference_table(y_nodes)
    m = degree
    if m + 1 >= len(table) or start >= len(table[m + 1]):
        return float("nan")
    s = (float(x) - x_nodes[start]) / h
    coeff = np.prod([s - j for j in range(m + 1)]) / factorial(m + 1)
    return float(coeff * table[m + 1][start])


def backward_next_term(x_nodes, y_nodes, x, end, degree):
    """Next term of the backward series after degree m = `degree`:

        t(t+1)...(t+m) / (m+1)!  *  N^(m+1) y_end,   t = (x - x_end)/h.

    Returns NaN when the table has no (m+1)-th difference ending at `end`.
    """
    x_nodes = np.asarray(x_nodes, dtype=float)
    h = x_nodes[1] - x_nodes[0]
    table = difference_table(y_nodes)
    m = degree
    if m + 1 >= len(table) or end - (m + 1) < 0:
        return float("nan")
    t = (float(x) - x_nodes[end]) / h
    coeff = np.prod([t + j for j in range(m + 1)]) / factorial(m + 1)
    return float(coeff * table[m + 1][end - (m + 1)])


def remainder_heuristic(x_nodes, y_nodes, x, window_nodes, degree):
    """Derivative-form remainder with f^(m+1) replaced by finite-difference estimates.

    R_m(x) = f^(m+1)(xi)/(m+1)! * prod (x - x_i).  We do not know f^(m+1); the usual
    approximation f^(m+1) ~ D^(m+1) y / h^(m+1) is applied to every (m+1)-th difference
    in the table, and the largest magnitude is used. The result is an order-of-magnitude
    estimate, NOT a rigorous bound: a bound needs max |f^(m+1)| on the whole interval,
    which eight samples of a real population cannot give.
    Returns NaN for degree 7 because the table has no 8th difference.
    """
    x_nodes = np.asarray(x_nodes, dtype=float)
    h = x_nodes[1] - x_nodes[0]
    table = difference_table(y_nodes)
    m = degree
    if m + 1 >= len(table):
        return float("nan")
    deriv_est = np.max(np.abs(table[m + 1])) / h ** (m + 1)
    nodal = np.prod([float(x) - xi for xi in np.asarray(window_nodes, dtype=float)])
    return float(deriv_est / factorial(m + 1) * abs(nodal))
