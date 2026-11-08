"""Finite difference table for equally spaced data."""
import numpy as np


def difference_table(y):
    """Return [y, first differences, second differences, ...] as a list of arrays.

    Each new column is (next value) - (current value) of the column before it.
    """
    table = [np.asarray(y, dtype=float)]
    while len(table[-1]) > 1:
        prev = table[-1]
        table.append(prev[1:] - prev[:-1])
    return table

