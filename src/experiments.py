"""Experiments for the census interpolation project."""
import numpy as np
import pandas as pd

from src.error_analysis import (backward_next_term, error_metrics, forward_next_term,
                                remainder_heuristic)
from src.exponential import fit_exponential
from src.newton import newton_backward, newton_forward, newton_local
from src.spline import spline_estimate

# Census counts refer to April 1 and the official annual estimates to July 1.
# With x measured in years from April 1, July 1 of year Y is x = Y + 0.25 (91 days).
JULY_OFFSET = 0.25


def coarse_grid_test(years, population, step=2):
    """Build a table from every `step`-th census and estimate the skipped census years.

    Forward windows start at the first kept node; backward windows end at the last kept node.
    Returns a DataFrame with one row per (target year, method, degree).
    """
    years = np.asarray(years, dtype=float)
    population = np.asarray(population, dtype=float)
    keep = np.arange(0, len(years), step)
    skipped = np.setdiff1d(np.arange(len(years)), keep)
    xs, ys = years[keep], population[keep]
    last = len(xs) - 1

    rows = []
    for i in skipped:
        target, true = years[i], population[i]
        for degree in range(1, last + 1):
            for method in ("forward", "backward"):
                if method == "forward":
                    used = xs[: degree + 1]
                    estimate = float(newton_forward(xs, ys, target, start=0, degree=degree))
                else:
                    used = xs[last - degree:]
                    estimate = float(newton_backward(xs, ys, target, end=last, degree=degree))
                error = estimate - true
                rows.append({
                    "year": int(target),
                    "task": "interpolation" if xs[0] <= target <= xs[-1] else "extrapolation",
                    "method": method,
                    "degree": degree,
                    "inside_window": bool(used.min() <= target <= used.max()),
                    "estimate": estimate,
                    "true": true,
                    "error": error,
                    "abs_error": abs(error),
                    "pct_error": 100.0 * abs(error) / true,
                })
    return pd.DataFrame(rows)


def coarse_grid_summary(df):
    """Mean absolute % error per (task, method, degree) for the coarse-grid results."""
    return (df.groupby(["task", "method", "degree"], as_index=False)
              .agg(n=("abs_error", "size"), MAE=("abs_error", "mean"),
                   MAPE_pct=("pct_error", "mean"), max_pct_error=("pct_error", "max")))


def coarse_grid_other_methods(years, population, step=2):
    """Coarse-grid test for the comparison methods (same kept and held-out censuses)."""
    years = np.asarray(years, dtype=float)
    population = np.asarray(population, dtype=float)
    keep = np.arange(0, len(years), step)
    skipped = np.setdiff1d(np.arange(len(years)), keep)
    xs, ys = years[keep], population[keep]
    expo = fit_exponential(xs, ys)
    models = {
        "cubic spline (natural)": lambda x: float(spline_estimate(xs, ys, x, "natural")),
        "cubic spline (not-a-knot)": lambda x: float(spline_estimate(xs, ys, x, "not-a-knot")),
        "exponential": lambda x: float(expo(x)),
    }
    rows = []
    for i in skipped:
        target, true = years[i], population[i]
        for name, model in models.items():
            est = model(target)
            rows.append({"year": int(target),
                         "task": "interpolation" if xs[0] <= target <= xs[-1] else "extrapolation",
                         "method": name, "estimate": est, "true": true, "error": est - true,
                         "abs_error": abs(est - true), "pct_error": 100 * abs(est - true) / true})
    return pd.DataFrame(rows)


def annual_estimates(years, population, degree=3, first=1950, last=2020):
    """Population on April 1 of every year first..last from the Newton polynomials.

    Census years keep their census count in `population`; other years carry the
    Newton estimate. `newton_estimate` is filled for every year (it equals the census
    count at census years, which checks the formulas). A degree-7 column (the single
    polynomial through all 8 censuses) is given for comparison.
    """
    years = np.asarray(years, dtype=float)
    population = np.asarray(population, dtype=float)
    grid = np.arange(first, last + 1, dtype=float)
    local, formula, start = newton_local(years, population, grid, degree)
    full = newton_forward(years, population, grid)
    census = dict(zip(years.astype(int), population))
    rows = []
    for k, y in enumerate(grid.astype(int)):
        is_census = y in census
        rows.append({
            "year": y,
            "reference_date": f"{y}-04-01",
            "value_type": "census count" if is_census else "Newton estimate",
            "population": census[y] if is_census else local[k],
            "newton_estimate": local[k],
            "newton_formula": formula[k],
            "newton_degree": degree,
            "window": f"{int(years[start[k]])}-{int(years[start[k] + degree])}",
            "newton_degree7_estimate": float(full[k]),
        })
    return pd.DataFrame(rows)


def _model_suite(years, population, degrees):
    """Return {(method, degree): callable(x) -> estimate} for the comparison."""
    expo = fit_exponential(years, population)
    suite = {}
    for m in degrees:
        suite[("Newton", m)] = lambda x, m=m: newton_local(years, population, x, m)[0]
    suite[("cubic spline (not-a-knot)", np.nan)] = lambda x: spline_estimate(years, population, x)
    suite[("cubic spline (natural)", np.nan)] = lambda x: spline_estimate(years, population, x,
                                                                         "natural")
    suite[("exponential", np.nan)] = lambda x: expo(x)
    return suite


def official_comparison(years, population, official, degrees=range(1, 8)):
    """Compare July 1 estimates for non-census years 1951-2019 with the official ones.

    The Census Bureau's annual estimates provide an external demographic reference
    derived from population-change information. However, the intercensal series is
    reconciled with decennial census benchmarks, so comparison is not completely
    statistically independent of the census observations used in interpolation.
    Every method is evaluated at July 1 (x = year + JULY_OFFSET).
    """
    years = np.asarray(years, dtype=float)
    population = np.asarray(population, dtype=float)
    census_years = set(years.astype(int))
    ref = official[(official["year"] > years[0]) & (official["year"] < years[-1])
                   & ~official["year"].isin(census_years)]
    x = ref["year"].to_numpy(dtype=float) + JULY_OFFSET
    rows = []
    for (method, degree), model in _model_suite(years, population, degrees).items():
        est = np.asarray(model(x), dtype=float)
        for yr, e, r, uni in zip(ref["year"], est, ref["population"], ref["universe"]):
            err = e - r
            rows.append({"year": int(yr), "reference_date": f"{int(yr)}-07-01",
                         "method": method, "degree": degree, "estimate": e,
                         "official": float(r), "universe": uni, "signed_error": err,
                         "abs_error": abs(err), "abs_pct_error": 100 * abs(err) / r})
    return pd.DataFrame(rows)


def comparison_metrics(df, group_cols=("method", "degree")):
    """MAE, RMSE, MAPE for each method over two periods: all years and 1980-2019.

    1980-2019 is reported separately because the 1950-1979 official figures include
    Armed Forces overseas while the census counts do not.
    """
    out = []
    periods = {"1951-2019 (all non-census years)": df,
               "1981-2019 (resident population only)": df[df["year"] > 1980]}
    for period, sub in periods.items():
        for key, g in sub.groupby(list(group_cols), dropna=False):
            row = dict(zip(group_cols, key))
            row["period"] = period
            row.update(error_metrics(g["estimate"], g["official"]))
            out.append(row)
    return pd.DataFrame(out)


def extrapolation_study(years, population, official, targets=(2021, 2023, 2025),
                        degrees=range(1, 8)):
    """Project July 1 of each target year past the last census and compare with official.

    Newton uses the backward formula with end = last census node (2020), so
    t = (x - 2020)/10 with x = target + 0.25. No result is clipped or adjusted.
    """
    years = np.asarray(years, dtype=float)
    population = np.asarray(population, dtype=float)
    last = len(years) - 1
    ref = official.set_index("year")
    expo = fit_exponential(years, population)
    rows = []
    for target in targets:
        x = target + JULY_OFFSET
        official_value = float(ref.loc[target, "population"])
        cands = []
        for m in degrees:
            est = float(newton_backward(years, population, x, end=last, degree=m))
            nxt = backward_next_term(years, population, x, last, m)
            cands.append(("Newton backward", m, est, nxt))
        cands.append(("cubic spline (not-a-knot)", np.nan,
                      float(spline_estimate(years, population, x)), np.nan))
        cands.append(("cubic spline (natural)", np.nan,
                      float(spline_estimate(years, population, x, "natural")), np.nan))
        cands.append(("exponential", np.nan, float(expo(x)), np.nan))
        for method, m, est, nxt in cands:
            err = est - official_value
            rows.append({"target_year": target, "reference_date": f"{target}-07-01",
                         "years_after_2020_census_year": target - int(years[-1]),
                         "t": (x - years[-1]) / (years[1] - years[0]),
                         "method": method, "degree": m, "estimate": est,
                         "official": official_value, "signed_error": err,
                         "abs_error": abs(err), "abs_pct_error": 100 * abs(err) / official_value,
                         "next_term_estimate": nxt})
    return pd.DataFrame(rows)


def truncation_study(years, population, official, degrees=range(1, 8)):
    """Compare the actual error of local Newton estimates with truncation estimates.

    For each non-census year (July 1) and degree m we record the actual error against
    the official value, the next omitted Newton term on the same side of the window,
    and the derivative-form heuristic. For m = 7 both estimates are unavailable
    (no 8th difference exists for 8 nodes), and are left blank on purpose.
    """
    years = np.asarray(years, dtype=float)
    population = np.asarray(population, dtype=float)
    census_years = set(years.astype(int))
    ref = official[(official["year"] > years[0]) & (official["year"] < years[-1])
                   & ~official["year"].isin(census_years)]
    rows = []
    for yr, r in zip(ref["year"], ref["population"]):
        x = yr + JULY_OFFSET
        for m in degrees:
            est, formula, start = newton_local(years, population, x, m)
            start = int(start[0])
            end = start + m
            if formula[0] == "forward":
                nxt = forward_next_term(years, population, x, start, m)
            else:
                nxt = backward_next_term(years, population, x, end, m)
            heur = remainder_heuristic(years, population, x, years[start:end + 1], m)
            rows.append({"year": int(yr), "degree": m, "formula": formula[0],
                         "estimate": float(est[0]), "official": float(r),
                         "actual_error": float(est[0]) - float(r),
                         "next_term_estimate": nxt, "remainder_heuristic": heur})
    return pd.DataFrame(rows)


def coarse_grid_local_windows(years, population, step=2):
    """Supplementary coarse-grid test with windows chosen around each target.

    Kept nodes: every `step`-th census (1950, 1970, 1990, 2010). For each held-out
    census inside the kept range (1960, 1980, 2000) and each degree m = 1, 2, 3, every
    window of m+1 consecutive kept nodes that brackets the target is used (for 1980
    with m = 2 there are two such windows, and both are reported). Forward and
    backward formulas are evaluated on the same window, and their difference is
    recorded as a check that they give the same polynomial.
    For the held-out census after the last kept node (2020), the backward formula is
    anchored at the last kept node (2010) with m = 1, 2, 3; this is extrapolation.
    """
    years = np.asarray(years, dtype=float)
    population = np.asarray(population, dtype=float)
    keep = np.arange(0, len(years), step)
    skipped = np.setdiff1d(np.arange(len(years)), keep)
    xs, ys = years[keep], population[keep]
    last = len(xs) - 1
    rows = []

    def record(target, true, degree, start, task, fwd, bwd):
        err = bwd - true
        rows.append({
            "year": int(target), "task": task, "degree": degree,
            "window": f"{int(xs[start])}-{int(xs[start + degree])}",
            "target_inside_window": bool(xs[start] <= target <= xs[start + degree]),
            "forward_estimate": fwd, "backward_estimate": bwd,
            "forward_minus_backward": (fwd - bwd) if not np.isnan(fwd) else np.nan,
            "estimate": bwd, "true": true, "error": err, "abs_error": abs(err),
            "pct_error": 100.0 * abs(err) / true,
        })

    for i in skipped:
        target, true = years[i], population[i]
        if xs[0] <= target <= xs[-1]:
            for degree in range(1, last + 1):
                for start in range(0, last - degree + 1):
                    if xs[start] <= target <= xs[start + degree]:
                        fwd = float(newton_forward(xs, ys, target, start=start, degree=degree))
                        bwd = float(newton_backward(xs, ys, target, end=start + degree,
                                                    degree=degree))
                        record(target, true, degree, start, "interpolation", fwd, bwd)
        else:
            for degree in range(1, last + 1):
                bwd = float(newton_backward(xs, ys, target, end=last, degree=degree))
                record(target, true, degree, last - degree, "extrapolation", np.nan, bwd)
    return pd.DataFrame(rows)


def coarse_grid_local_summaries(df):
    """Two summaries of coarse_grid_local_windows() results.

    window_cases: mean across valid window cases (each window counts once, so a
        target with two valid windows, 1980 at degree 2, counts twice).
    target_balanced: errors are first averaged over the windows of each target
        year, then averaged over target years, so every held-out year has equal weight.
    Both report the number of target years and of window cases.
    """
    window_cases = (df.groupby(["task", "degree"], as_index=False)
                      .agg(target_years=("year", "nunique"), window_cases=("year", "size"),
                           MAE=("abs_error", "mean"), MAPE_pct=("pct_error", "mean"),
                           max_pct_error=("pct_error", "max")))
    per_year = (df.groupby(["task", "degree", "year"], as_index=False)
                  .agg(windows=("year", "size"), abs_error=("abs_error", "mean"),
                       pct_error=("pct_error", "mean")))
    target_balanced = (per_year.groupby(["task", "degree"], as_index=False)
                         .agg(target_years=("year", "size"), window_cases=("windows", "sum"),
                              MAE=("abs_error", "mean"), MAPE_pct=("pct_error", "mean"),
                              max_pct_error=("pct_error", "max")))
    return window_cases, target_balanced
