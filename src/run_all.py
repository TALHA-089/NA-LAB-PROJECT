"""Run every experiment and write all result tables and figures.

Run from the project root:  python -m src.run_all
Inputs:  data/census_decennial.csv, data/official_estimates.csv
Outputs: results/*.csv and results/figures/*.png
"""
import math
from pathlib import Path

import pandas as pd

from src.data_loader import load_census, load_official_estimates
from src.differences import difference_table_frame
from src.experiments import (annual_estimates, coarse_grid_local_windows,
                             coarse_grid_other_methods, coarse_grid_summary,
                             coarse_grid_test, comparison_metrics, extrapolation_study,
                             official_comparison, truncation_study)
from src.exponential import fit_exponential
from src.plots import (plot_error_vs_degree, plot_error_vs_distance, plot_error_vs_year,
                       plot_fitted_curve)

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures"


def save(df, name):
    df.to_csv(RESULTS / name, index=False)
    print(f"  results/{name}  ({len(df)} rows)")


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    years, population = load_census()
    official = load_official_estimates()
    print("Writing result tables:")

    table = difference_table_frame(years, population).rename(columns={"x": "year",
                                                                      "y": "population"})
    table["year"] = table["year"].astype(int)
    save(table, "difference_table.csv")

    save(annual_estimates(years, population, degree=3), "annual_estimates.csv")

    coarse = coarse_grid_test(years, population)
    save(coarse, "coarse_grid_results.csv")
    save(coarse_grid_summary(coarse), "coarse_grid_summary.csv")
    save(coarse_grid_other_methods(years, population), "coarse_grid_other_methods.csv")
    save(coarse_grid_local_windows(years, population), "coarse_grid_local_window_results.csv")

    comparison = official_comparison(years, population, official)
    save(comparison, "official_comparison.csv")
    metrics = comparison_metrics(comparison)
    save(metrics, "official_comparison_metrics.csv")

    extrap = extrapolation_study(years, population, official)
    save(extrap, "extrapolation_results.csv")

    trunc = truncation_study(years, population, official)
    save(trunc, "truncation_analysis.csv")
    trunc_summary = (trunc.assign(abs_actual=trunc["actual_error"].abs(),
                                  abs_next=trunc["next_term_estimate"].abs())
                     .groupby("degree", as_index=False)
                     .agg(mean_abs_actual_error=("abs_actual", "mean"),
                          mean_abs_next_term=("abs_next", "mean"),
                          mean_remainder_heuristic=("remainder_heuristic", "mean")))
    save(trunc_summary, "truncation_summary.csv")

    expo = fit_exponential(years, population)
    save(pd.DataFrame([{"A_population_at_1950": expo.A, "k_per_year": expo.k,
                        "annual_growth_pct": 100 * (math.exp(expo.k) - 1),
                        "doubling_time_years": expo.doubling_time}]),
         "exponential_fit.csv")

    # One summary table for the report: interpolation and extrapolation side by side.
    degree_official = metrics[metrics["method"] == "Newton"]
    rows = []
    for _, r in metrics.iterrows():
        rows.append({"experiment": "interpolation vs official, " + r["period"],
                     "method": r["method"] if r["method"] != "Newton"
                     else f"Newton degree {int(r['degree'])}",
                     "n": r["n"], "MAE": r["MAE"], "RMSE": r["RMSE"], "MAPE_pct": r["MAPE_pct"]})
    for (method, degree), g in extrap.groupby(["method", "degree"], dropna=False):
        label = method if pd.isna(degree) else f"{method} degree {int(degree)}"
        rows.append({"experiment": "extrapolation 2021/2023/2025 vs official",
                     "method": label, "n": len(g), "MAE": g["abs_error"].mean(),
                     "RMSE": (g["signed_error"] ** 2).mean() ** 0.5,
                     "MAPE_pct": g["abs_pct_error"].mean()})
    save(pd.DataFrame(rows), "metrics_summary.csv")

    print("Drawing figures:")
    plot_fitted_curve(years, population, official, FIGURES / "population_fitted_curve.png")
    plot_error_vs_year(comparison, FIGURES / "error_vs_year.png")
    plot_error_vs_degree(coarse_grid_summary(coarse), degree_official, extrap,
                         FIGURES / "error_vs_degree.png")
    plot_error_vs_distance(extrap, FIGURES / "error_vs_distance.png")
    for f in sorted(FIGURES.glob("*.png")):
        print(f"  results/figures/{f.name}")


if __name__ == "__main__":
    main()
