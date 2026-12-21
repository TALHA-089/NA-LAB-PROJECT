"""The four figures required by the proposal, drawn from saved result tables."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

from src.newton import newton_forward, newton_local

MILLIONS = FuncFormatter(lambda v, _: f"{v / 1e6:,.0f}")
STYLE = {"Newton": "#1f77b4", "Newton backward": "#1f77b4",
         "cubic spline (not-a-knot)": "#2ca02c", "cubic spline (natural)": "#98df8a",
         "exponential": "#d62728"}


def _finish(fig, ax, path):
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def plot_fitted_curve(years, population, official, path):
    """Plot 1: census counts, Newton polynomials, and the official estimates."""
    fine = np.linspace(years[0], years[-1], 701)
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.plot(official["year"] + 0.25, official["population"], ".", color="0.55", ms=4,
            label="Census Bureau annual estimate (July 1)")
    ax.plot(fine, newton_forward(years, population, fine), color="#1f77b4", lw=1.8,
            label="Newton polynomial, degree 7 (all 8 censuses)")
    ax.plot(fine, newton_local(years, population, fine, 3)[0], "--", color="#ff7f0e", lw=1.3,
            label="Newton, local cubic (4 nearest censuses)")
    ax.plot(years, population, "o", color="k", ms=6, zorder=5,
            label="Decennial census count (April 1), training node")
    coarse = years[::2]
    ax.plot(coarse, population[::2], "s", mfc="none", mec="#d62728", ms=11, mew=1.5,
            label="Node kept in the coarse-grid test")
    ax.yaxis.set_major_formatter(MILLIONS)
    ax.set_xlabel("Year")
    ax.set_ylabel("US resident population (millions)")
    ax.set_title("US population 1950-2025: census counts and Newton interpolating polynomials")
    ax.legend(fontsize=8.5, loc="upper left")
    _finish(fig, ax, path)


def plot_error_vs_year(comparison, path):
    """Plot 2: signed % error against the official estimate, by year."""
    fig, ax = plt.subplots(figsize=(9, 5))
    picks = [("Newton", 3, "Newton local cubic (degree 3)", "-"),
             ("Newton", 7, "Newton degree 7 (all censuses)", "-"),
             ("cubic spline (not-a-knot)", None, "Cubic spline (not-a-knot)", "--"),
             ("exponential", None, "Exponential growth", ":")]
    for method, degree, label, ls in picks:
        sub = comparison[comparison["method"] == method]
        if degree is not None:
            sub = sub[sub["degree"] == degree]
            color = "#1f77b4" if degree == 3 else "#9467bd"
        else:
            color = STYLE[method]
        pct = 100 * sub["signed_error"] / sub["official"]
        ax.plot(sub["year"], pct, ls, marker=".", color=color, label=label)
    ax.axhline(0, color="k", lw=0.8)
    ax.axvspan(1950, 1980, color="0.9", zorder=0,
               label="Official series includes Armed Forces overseas")
    for c in range(1960, 2020, 10):
        ax.axvline(c, color="0.75", lw=0.6, ls=":")
    ax.set_xlabel("Year (estimate for July 1)")
    ax.set_ylabel("Signed error vs official estimate (% of official)")
    ax.set_title("Error of interpolated July 1 population against Census Bureau estimates")
    ax.legend(fontsize=8.5)
    _finish(fig, ax, path)


def plot_error_vs_degree(coarse_summary, degree_official, extrap, path):
    """Plot 3: error against Newton polynomial degree (three experiments)."""
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.4))
    ax = axes[0]
    for task, marker in (("interpolation", "o"), ("extrapolation", "s")):
        for method, ls in (("forward", "-"), ("backward", "--")):
            sub = coarse_summary[(coarse_summary["task"] == task)
                                 & (coarse_summary["method"] == method)]
            ax.plot(sub["degree"], sub["MAPE_pct"], ls, marker=marker,
                    label=f"{method}, {task}")
    ax.set_title("Coarse-grid test (h = 20 years)")
    ax.set_xlabel("Polynomial degree")
    ax.set_ylabel("Mean absolute % error")
    ax.set_xticks([1, 2, 3])
    ax.legend(fontsize=7.5)
    ax.grid(True, alpha=0.3)

    ax = axes[1]
    for period, ls in (("1951-2019 (all non-census years)", "-"),
                       ("1981-2019 (resident population only)", "--")):
        sub = degree_official[degree_official["period"] == period]
        ax.plot(sub["degree"], sub["MAPE_pct"], ls, marker="o", label=period)
    ax.set_title("Local Newton vs official estimates")
    ax.set_xlabel("Polynomial degree")
    ax.set_ylabel("MAPE (%)")
    ax.set_xticks(range(1, 8))
    ax.legend(fontsize=7.5)
    ax.grid(True, alpha=0.3)

    ax = axes[2]
    newton = extrap[extrap["method"] == "Newton backward"]
    for target, marker in zip(sorted(newton["target_year"].unique()), "o^s"):
        sub = newton[newton["target_year"] == target]
        ax.plot(sub["degree"], sub["abs_pct_error"], marker=marker, label=f"July 1, {target}")
    ax.set_yscale("log")
    ax.set_title("Backward extrapolation past 2020")
    ax.set_xlabel("Polynomial degree")
    ax.set_ylabel("Absolute % error (log scale)")
    ax.set_xticks(range(1, 8))
    ax.legend(fontsize=7.5)
    ax.grid(True, alpha=0.3, which="both")
    fig.suptitle("Error against Newton polynomial degree")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def plot_error_vs_distance(extrap, path):
    """Plot 4: absolute % error against years beyond the 2020 census."""
    fig, ax = plt.subplots(figsize=(9, 5))
    newton = extrap[extrap["method"] == "Newton backward"]
    cmap = plt.get_cmap("Blues")
    for m in sorted(newton["degree"].unique()):
        sub = newton[newton["degree"] == m]
        ax.plot(sub["years_after_2020_census_year"], sub["abs_pct_error"], "-o",
                color=cmap(0.3 + 0.1 * m), lw=1.2, ms=4, label=f"Newton backward, degree {int(m)}")
    for method in ("cubic spline (not-a-knot)", "cubic spline (natural)", "exponential"):
        sub = extrap[extrap["method"] == method]
        ax.plot(sub["years_after_2020_census_year"], sub["abs_pct_error"], "--s",
                color=STYLE[method], lw=1.8, label=method)
    ax.set_yscale("log")
    ax.set_xticks([1, 3, 5])
    ax.set_xlabel("Target year minus 2020 (estimates for July 1; t = (year + 0.25 - 2020)/10)")
    ax.set_ylabel("Absolute % error vs official estimate (log scale)")
    ax.set_title("Projection error against distance beyond 2020 (official Vintage 2025)")
    ax.legend(fontsize=8, ncol=2)
    ax.grid(True, alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)
