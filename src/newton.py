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
