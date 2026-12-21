"""Finite difference table for equally spaced data.

The table is built by hand: every entry of column k+1 is
    D^(k+1) y_i = D^k y_(i+1) - D^k y_i,
so no library difference routine (such as numpy.diff) is used.
"""
import numpy as np
import pandas as pd


def difference_table(y):
    """Return [y, first differences, second differences, ...] as a list of arrays.

    Column k has len(y) - k entries, so the list has the triangular shape of the
    textbook table. table[k][i] is the forward difference D^k y_i, and
    table[k][n-k] (the last entry of column k) is the backward difference N^k y_n.
    """
    values = np.asarray(y, dtype=float)
    if values.ndim != 1 or len(values) < 1:
        raise ValueError("y must be a non-empty 1-D sequence")
    if not np.all(np.isfinite(values)):
        raise ValueError("y must contain only finite numbers")
    table = [values]
    while len(table[-1]) > 1:
        prev = table[-1]
        nxt = np.empty(len(prev) - 1)
        for i in range(len(prev) - 1):
            nxt[i] = prev[i + 1] - prev[i]
        table.append(nxt)
    return table


def difference_table_frame(x, y):
    """Return the difference table as a DataFrame (one row per node, blank below the triangle).

    x must be equally spaced; it is only used to label the rows.
    """
    x = np.asarray(x, dtype=float)
    if x.shape != np.asarray(y).shape:
        raise ValueError("x and y must have the same length")
    steps = x[1:] - x[:-1]
    if len(x) > 1 and (steps[0] <= 0 or not np.allclose(steps, steps[0])):
        raise ValueError("x must be increasing and equally spaced")
    table = difference_table(y)
    columns = {"x": x}
    for k, col in enumerate(table):
        name = "y" if k == 0 else f"Delta^{k} y"
        padded = np.full(len(x), np.nan)
        padded[: len(col)] = col
        columns[name] = padded
    return pd.DataFrame(columns)
