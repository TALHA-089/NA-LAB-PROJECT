"""Thin service layer between the Streamlit pages and the numerical engine in ``src/``.

Every estimate is produced by calling the existing backend functions
(``newton_forward``, ``newton_backward``, ``newton_local``, ``spline_estimate``,
``fit_exponential``, ``extrapolation_study`` ...). This module only validates user input,
chooses arguments, and packages the backend output for display. It has no Streamlit
dependency, so it can be unit-tested directly.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from src.data_loader import load_census, load_official_estimates
from src.differences import difference_table, difference_table_frame
from src.error_analysis import backward_next_term, forward_next_term
from src.experiments import JULY_OFFSET, coarse_grid_local_summaries, extrapolation_study
from src.exponential import fit_exponential
from src.newton import local_window, newton_backward, newton_forward, newton_local
from src.spline import spline_estimate
from ui.paths import figures_dir, report_dir, results_dir

log = logging.getLogger("population_studio")

MIN_YEAR, MAX_YEAR = 1950, 2025
REFERENCE_DATES = ("April 1", "July 1")
EXTRAPOLATION_TARGETS = (2021, 2023, 2025)

METHODS = {
    "newton_local": "Newton Local Interpolation",
    "newton_forward": "Newton Forward Interpolation",
    "newton_backward": "Newton Backward Interpolation",
    "spline_not_a_knot": "Cubic Spline — Not-a-Knot",
    "spline_natural": "Cubic Spline — Natural",
    "exponential": "Exponential Growth Model",
}
NEWTON_METHODS = ("newton_local", "newton_forward", "newton_backward")

UNIVERSE_LABELS = {
    "resident": "Resident population",
    "resident_plus_armed_forces_overseas": "Resident population plus Armed Forces overseas",
}


class InputError(ValueError):
    """A user input that the numerical methods cannot accept (shown to the user as-is)."""


class ResultFileError(RuntimeError):
    """A saved result file is missing, empty or unreadable."""


# ---------------------------------------------------------------- data access
def census():
    """(years, population) from data/census_decennial.csv via the existing loader."""
    return load_census()


def official():
    """Official July 1 Census Bureau estimates via the existing loader."""
    return load_official_estimates()


def census_frame() -> pd.DataFrame:
    years, pop = census()
    return pd.DataFrame({"Census year": years.astype(int),
                         "Census date": [f"{int(y)}-04-01" for y in years],
                         "Population (census count)": pop.astype(np.int64)})


def finite_difference_frame() -> pd.DataFrame:
    """The complete triangular table from ``difference_table_frame`` with readable headers."""
    years, pop = census()
    df = difference_table_frame(years, pop)
    names = {"x": "Year", "y": "Population y"}
    sup = "¹²³⁴⁵⁶⁷⁸⁹"
    for k in range(1, len(years)):
        names[f"Delta^{k} y"] = f"Δ{sup[k - 1] if k > 1 else ''}y"
    df = df.rename(columns=names)
    df["Year"] = df["Year"].astype(int)
    return df


def result_path(name: str) -> Path:
    return results_dir() / name


def load_result(name: str) -> pd.DataFrame:
    """Read a saved CSV from results/; raise ResultFileError with a readable message."""
    path = result_path(name)
    if not path.is_file():
        raise ResultFileError(f"results/{name} was not found. Run “Regenerate All "
                              "Experiments” or `python -m src.run_all` to create it.")
    try:
        df = pd.read_csv(path)
    except pd.errors.EmptyDataError as exc:
        raise ResultFileError(f"results/{name} is empty.") from exc
    except Exception as exc:  # unreadable or malformed file
        log.exception("could not read %s", path)
        raise ResultFileError(f"results/{name} could not be read ({type(exc).__name__}).") from exc
    if df.empty:
        raise ResultFileError(f"results/{name} has no rows.")
    return df


def local_window_summaries(df: pd.DataFrame):
    """(window_cases, target_balanced) summaries using the backend's own function."""
    return coarse_grid_local_summaries(df)


def figure_path(name: str) -> Path:
    return figures_dir() / name


def report_path(name: str) -> Path:
    return report_dir() / name


# ---------------------------------------------------------------- input checks
def x_value(year, reference_date: str) -> float:
    """Model time x for a target date: April 1 of Y is x = Y, July 1 is x = Y + 0.25."""
    try:
        y = float(year)
    except (TypeError, ValueError):
        raise InputError("The target year must be a whole number.") from None
    if not y.is_integer():
        raise InputError("The target year must be a whole number.")
    if not MIN_YEAR <= y <= MAX_YEAR:
        raise InputError(f"The target year must be between {MIN_YEAR} and {MAX_YEAR}.")
    if reference_date not in REFERENCE_DATES:
        raise InputError("The reference date must be April 1 or July 1.")
    return y + (JULY_OFFSET if reference_date == "July 1" else 0.0)


def max_degree() -> int:
    return len(census()[0]) - 1


def check_degree(degree) -> int:
    n_max = max_degree()
    if degree is None or int(degree) != degree or not 1 <= int(degree) <= n_max:
        raise InputError(f"The polynomial degree must be a whole number from 1 to {n_max}.")
    return int(degree)


def default_window(year, reference_date, degree):
    """(start, end) node indices of the window newton_local would choose for this target."""
    years, _ = census()
    x = x_value(year, reference_date)
    degree = check_degree(degree)
    h = years[1] - years[0]
    start = local_window(len(years), (x - years[0]) / h, degree)
    return start, start + degree


def valid_forward_starts(degree):
    degree = check_degree(degree)
    return list(range(0, len(census()[0]) - degree))


def valid_backward_ends(degree):
    degree = check_degree(degree)
    return list(range(degree, len(census()[0])))


# ---------------------------------------------------------------- calculator
@dataclass
class Estimate:
    method: str
    method_label: str
    year: int
    reference_date: str
    x: float
    value: float
    classification: str              # census count | interpolation | extrapolation | outside window
    within_census_range: bool
    degree: int | None = None
    formula: str | None = None       # "forward" / "backward" for Newton
    window: tuple | None = None      # (first census year, last census year) used
    window_years: list = field(default_factory=list)
    position_symbol: str | None = None   # "s" or "t"
    position: float | None = None
    differences: pd.DataFrame | None = None
    next_term: float | None = None
    census_count: float | None = None
    official: dict | None = None
    notes: list = field(default_factory=list)

    @property
    def is_extrapolation(self) -> bool:
        return not self.within_census_range


def official_reference(year: int) -> dict | None:
    """The official July 1 estimate for a year (or None) with its universe and series."""
    off = official()
    row = off[off["year"] == int(year)]
    if row.empty:
        return None
    r = row.iloc[0]
    return {"year": int(r["year"]), "value": float(r["population"]),
            "reference_date": str(r["reference_date"]), "universe": str(r["universe"]),
            "universe_label": UNIVERSE_LABELS.get(str(r["universe"]), str(r["universe"])),
            "series": str(r["series"])}


def _difference_rows(table, indices, symbol, node_label):
    rows = []
    for k, i in enumerate(indices):
        sup = "" if k < 2 else "⁰¹²³⁴⁵⁶⁷⁸⁹"[k]
        label = "y" if k == 0 else f"{symbol}{sup}y"
        rows.append({"Order k": k, "Difference": f"{label} at {node_label}",
                     "Value": float(table[k][i])})
    return pd.DataFrame(rows)


def calculate(method: str, year, reference_date: str, degree=None, start=None, end=None
              ) -> Estimate:
    """Estimate the population with one method, calling the existing backend function."""
    if method not in METHODS:
        raise InputError("Unknown numerical method.")
    x = x_value(year, reference_date)
    year = int(year)
    years, pop = census()
    h = years[1] - years[0]
    within = bool(years[0] <= x <= years[-1])
    census_years = dict(zip(years.astype(int), pop))
    is_node = reference_date == "April 1" and year in census_years
    est = Estimate(method=method, method_label=METHODS[method], year=year,
                   reference_date=reference_date, x=x, value=float("nan"),
                   classification="", within_census_range=within,
                   census_count=float(census_years[year]) if is_node else None)
    table = difference_table(pop)

    if method in NEWTON_METHODS:
        degree = check_degree(degree)
        est.degree = degree
        if method == "newton_local":
            values, formulas, starts = newton_local(years, pop, x, degree)
            est.value = float(values[0])
            est.formula = str(formulas[0])
            s_idx = int(starts[0])
            e_idx = s_idx + degree
        elif method == "newton_forward":
            if start is None:
                start = default_window(year, reference_date, degree)[0]
            if start not in valid_forward_starts(degree):
                raise InputError(f"A degree-{degree} forward window cannot start at that census: "
                                 f"it needs {degree + 1} consecutive censuses.")
            s_idx, e_idx = int(start), int(start) + degree
            est.value = float(newton_forward(years, pop, x, start=s_idx, degree=degree))
            est.formula = "forward"
        else:
            if end is None:
                end = default_window(year, reference_date, degree)[1]
            if end not in valid_backward_ends(degree):
                raise InputError(f"A degree-{degree} backward window cannot end at that census: "
                                 f"it needs {degree + 1} consecutive censuses.")
            s_idx, e_idx = int(end) - degree, int(end)
            est.value = float(newton_backward(years, pop, x, end=e_idx, degree=degree))
            est.formula = "backward"
        est.window = (int(years[s_idx]), int(years[e_idx]))
        est.window_years = [int(v) for v in years[s_idx:e_idx + 1]]
        if est.formula == "forward":
            est.position_symbol, est.position = "s", float((x - years[s_idx]) / h)
            est.differences = _difference_rows(table, [s_idx] * (degree + 1), "Δ",
                                               f"{int(years[s_idx])}")
            est.next_term = forward_next_term(years, pop, x, s_idx, degree)
        else:
            est.position_symbol, est.position = "t", float((x - years[e_idx]) / h)
            est.differences = _difference_rows(table, [e_idx - k for k in range(degree + 1)],
                                               "∇", f"{int(years[e_idx])}")
            est.next_term = backward_next_term(years, pop, x, e_idx, degree)
        if est.next_term is not None and np.isnan(est.next_term):
            est.next_term = None
        inside_window = years[s_idx] <= x <= years[e_idx]
    else:
        if method == "spline_not_a_knot":
            est.value = float(spline_estimate(years, pop, x, "not-a-knot"))
        elif method == "spline_natural":
            est.value = float(spline_estimate(years, pop, x, "natural"))
        else:
            fit = fit_exponential(years, pop)
            est.value = float(fit(x))
            est.notes.append(f"Least-squares fit on ln P: P(x) = {fit.A:,.0f} · "
                             f"exp({fit.k:.6f} (x − {fit.x_ref:.0f})). The curve does not "
                             "pass through the census points.")
        est.window = (int(years[0]), int(years[-1]))
        est.window_years = [int(v) for v in years]
        inside_window = within

    if not within:
        est.classification = "extrapolation"
    elif is_node:
        est.classification = "census count"
    elif not inside_window:
        est.classification = "outside window"
    else:
        est.classification = "interpolation"
    est.official = official_reference(year)
    return est


def formula_latex(est: Estimate) -> str:
    """LaTeX for the formula behind an estimate."""
    if est.method in NEWTON_METHODS and est.formula == "forward":
        return (r"\begin{aligned} P(x) &= y_0 + s\,\Delta y_0 + \frac{s(s-1)}{2!}\Delta^2 y_0 "
                r"+ \cdots \\ &\quad + \frac{s(s-1)\cdots(s-m+1)}{m!}\Delta^m y_0, \qquad "
                r"s = \frac{x - x_0}{h} \end{aligned}")
    if est.method in NEWTON_METHODS:
        return (r"\begin{aligned} P(x) &= y_n + t\,\nabla y_n + \frac{t(t+1)}{2!}\nabla^2 y_n "
                r"+ \cdots \\ &\quad + \frac{t(t+1)\cdots(t+m-1)}{m!}\nabla^m y_n, \qquad "
                r"t = \frac{x - x_n}{h} \end{aligned}")
    if est.method.startswith("spline"):
        bc = ("S'''\\text{ continuous at the 2nd and 7th knots (not-a-knot)}"
              if est.method == "spline_not_a_knot"
              else "S''(x_0) = S''(x_n) = 0\\ \\text{(natural)}")
        return (r"\begin{aligned} S(x) &= a_i + b_i(x-x_i) + c_i(x-x_i)^2 + d_i(x-x_i)^3 \\ "
                r"& x \in [x_i, x_{i+1}], \quad " + bc + r" \end{aligned}")
    return r"P(x) = A\,e^{k(x - 1950)},\qquad \ln A,\ k \text{ from least squares on } \ln P"


# ---------------------------------------------------------------- comparison
COMPARISON_SUITE = (
    ("Newton local, degree 1", "newton_local", 1),
    ("Newton local, degree 2", "newton_local", 2),
    ("Newton local, degree 3", "newton_local", 3),
    ("Newton, degree 7 (all 8 censuses)", "newton_forward", 7),
    ("Cubic spline (not-a-knot)", "spline_not_a_knot", None),
    ("Cubic spline (natural)", "spline_natural", None),
    ("Exponential growth", "exponential", None),
)


def compare_methods(year, reference_date: str, baseline: str = "Newton local, degree 3"
                    ) -> pd.DataFrame:
    """One row per method; errors against the official estimate only for July 1 targets."""
    rows = []
    for label, method, degree in COMPARISON_SUITE:
        kwargs = {"degree": degree}
        if method == "newton_forward":
            kwargs["start"] = 0        # degree 7 uses every census
        est = calculate(method, year, reference_date, **kwargs)
        rows.append({"Method": label, "Estimated population": est.value,
                     "Classification": est.classification})
    df = pd.DataFrame(rows)
    if baseline not in set(df["Method"]):
        raise InputError("Unknown baseline method.")
    base = float(df.loc[df["Method"] == baseline, "Estimated population"].iloc[0])
    df["Difference from baseline"] = df["Estimated population"] - base
    ref = official_reference(int(year))
    if ref is not None and reference_date == "July 1":
        df["Official reference (July 1)"] = ref["value"]
        df["Signed error"] = df["Estimated population"] - ref["value"]
        df["Absolute error"] = df["Signed error"].abs()
        df["Absolute % error"] = 100 * df["Absolute error"] / ref["value"]
    return df


# ---------------------------------------------------------------- extrapolation
def extrapolation(target: int) -> pd.DataFrame:
    """Newton backward (degrees 1-7), splines and exponential for one target year.

    Calls the existing ``extrapolation_study`` so the numbers are identical to
    results/extrapolation_results.csv.
    """
    if int(target) not in EXTRAPOLATION_TARGETS:
        raise InputError("Extrapolation targets are 2021, 2023 and 2025 (the official "
                         "Vintage 2025 years used in the project).")
    years, pop = census()
    return extrapolation_study(years, pop, official(), targets=(int(target),))


# ---------------------------------------------------------------- overview curves
def overview_curves(step: float = 0.25) -> pd.DataFrame:
    """Newton local cubic and degree-7 curves on a fine grid over the census range."""
    years, pop = census()
    grid = np.arange(years[0], years[-1] + step / 2, step)
    local = newton_local(years, pop, grid, 3)[0]
    full = newton_forward(years, pop, grid)
    return pd.DataFrame({"x": grid, "Newton local cubic": local, "Newton degree 7": full})


# ---------------------------------------------------------------- formatting
def fmt_pop(value) -> str:
    """Comma-separated whole persons, e.g. 237,041,704."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "—"
    return f"{round(float(value)):,}"


def fmt_signed(value) -> str:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "—"
    return f"{round(float(value)):+,}"
