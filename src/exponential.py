"""Global exponential growth model P(x) = A * exp(k (x - x_ref)).

Fitting method: ordinary least squares on ln P (a straight line in x), which gives
ln A and k in closed form. This minimises squared *relative* error approximately,
not squared error in persons, and the curve does not pass through the census points.
Assumption: one constant growth rate k over the whole fitting period.
"""
from dataclasses import dataclass

import numpy as np


@dataclass
class ExponentialFit:
    A: float           # population at x_ref
    k: float           # continuous growth rate per year
    x_ref: float       # reference year (the first node)

    def __call__(self, x):
        return self.A * np.exp(self.k * (np.asarray(x, dtype=float) - self.x_ref))

    @property
    def doubling_time(self):
        return np.log(2.0) / self.k


def fit_exponential(x_nodes, y_nodes):
    """Least-squares fit of ln y = ln A + k (x - x_ref), with x_ref = first node."""
    x = np.asarray(x_nodes, dtype=float)
    y = np.asarray(y_nodes, dtype=float)
    if len(x) < 2 or np.any(y <= 0):
        raise ValueError("need at least 2 positive observations")
    u = x - x[0]
    z = np.log(y)
    # Normal equations for a straight line z = a + k u, written out explicitly.
    n = len(u)
    k = (n * np.sum(u * z) - np.sum(u) * np.sum(z)) / (n * np.sum(u * u) - np.sum(u) ** 2)
    a = (np.sum(z) - k * np.sum(u)) / n
    return ExponentialFit(A=float(np.exp(a)), k=float(k), x_ref=float(x[0]))
