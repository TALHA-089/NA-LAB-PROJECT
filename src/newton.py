"""Newton forward and backward difference interpolation (equally spaced nodes)."""
import numpy as np

from src.differences import difference_table


def _prepare(x_nodes, y_nodes):
    """Validate the nodes and return (x_nodes, y_nodes, h, difference table)."""
    x_nodes = np.asarray(x_nodes, dtype=float)
    y_nodes = np.asarray(y_nodes, dtype=float)
    if x_nodes.ndim != 1 or x_nodes.shape != y_nodes.shape:
        raise ValueError("x_nodes and y_nodes must be 1-D arrays of the same length")
    if len(x_nodes) < 2:
        raise ValueError("need at least 2 nodes")
    steps = np.diff(x_nodes)
    h = steps[0]
    if h <= 0 or not np.allclose(steps, h):
        raise ValueError("nodes must be increasing and equally spaced")
    return x_nodes, y_nodes, h, difference_table(y_nodes)


def newton_forward(x_nodes, y_nodes, x, start=0, degree=None):
    """Newton forward interpolation using nodes start .. start+degree.

    P(x) = y_s + s*D y_s + s(s-1)/2! * D^2 y_s + ...,  with s = (x - x_start)/h.
    If degree is None, every node from `start` to the last one is used.
    """
    x_nodes, y_nodes, h, table = _prepare(x_nodes, y_nodes)
    last = len(x_nodes) - 1
    if degree is None:
        degree = last - start
    if start < 0 or degree < 0 or start + degree > last:
        raise ValueError("window start .. start+degree is outside the table")
    s = (np.asarray(x, dtype=float) - x_nodes[start]) / h
    result = 0.0
    term = 1.0
    for k in range(degree + 1):
        result = result + term * table[k][start]      # table[k][start] = D^k y_start
        term = term * (s - k) / (k + 1)
    return result


def newton_backward(x_nodes, y_nodes, x, end=None, degree=None):
    """Newton backward interpolation using nodes end-degree .. end.

    P(x) = y_e + t*N y_e + t(t+1)/2! * N^2 y_e + ...,  with t = (x - x_end)/h.
    If end is None, the last node is used. If degree is None, every node up to `end` is used.
    """
    x_nodes, y_nodes, h, table = _prepare(x_nodes, y_nodes)
    last = len(x_nodes) - 1
    if end is None:
        end = last
    if degree is None:
        degree = end
    if end > last or degree < 0 or end - degree < 0:
        raise ValueError("window end-degree .. end is outside the table")
    t = (np.asarray(x, dtype=float) - x_nodes[end]) / h
    result = 0.0
    term = 1.0
    for k in range(degree + 1):
        result = result + term * table[k][end - k]    # table[k][end-k] = N^k y_end
        term = term * (t + k) / (k + 1)
    return result


def local_window(n_nodes, x_index_float, degree):
    """Choose the start node of a window of degree+1 consecutive nodes around a point.

    x_index_float is the position of the point in node units, (x - x_0)/h.
    The window is centred on the interval that contains the point and shifted
    inwards when it would run past either end of the table.
    """
    if not 1 <= degree <= n_nodes - 1:
        raise ValueError("degree must be between 1 and n_nodes - 1")
    interval = int(np.clip(np.floor(x_index_float), 0, n_nodes - 2))
    start = interval - (degree - 1) // 2
    return int(np.clip(start, 0, n_nodes - 1 - degree))


def newton_local(x_nodes, y_nodes, x, degree):
    """Evaluate a degree-`degree` Newton polynomial on the nodes nearest to each x.

    Points in the first half of the table use the forward formula and points in the
    second half (and beyond the last node) use the backward formula, as the proposal
    describes. Both formulas give the same polynomial on the same window; the choice
    only decides which end of the window the series is expanded from.
    Returns (values, method_used, window_start) arrays.
    """
    x_nodes = np.asarray(x_nodes, dtype=float)
    xs = np.atleast_1d(np.asarray(x, dtype=float))
    h = x_nodes[1] - x_nodes[0]
    n = len(x_nodes)
    values, methods, starts = [], [], []
    for xv in xs:
        start = local_window(n, (xv - x_nodes[0]) / h, degree)
        end = start + degree
        if xv - x_nodes[0] < (x_nodes[-1] - x_nodes[0]) / 2:
            values.append(float(newton_forward(x_nodes, y_nodes, xv, start=start, degree=degree)))
            methods.append("forward")
        else:
            values.append(float(newton_backward(x_nodes, y_nodes, xv, end=end, degree=degree)))
            methods.append("backward")
        starts.append(start)
    return np.array(values), np.array(methods), np.array(starts)
