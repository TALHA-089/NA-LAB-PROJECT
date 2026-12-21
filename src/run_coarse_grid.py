"""Run the coarse-grid test on the real census data.

Run from the project root:  python -m src.run_coarse_grid
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.data_loader import load_census
from src.experiments import coarse_grid_test

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"


def main():
    years, population = load_census()
    df = coarse_grid_test(years, population)

    (RESULTS_DIR / "figures").mkdir(parents=True, exist_ok=True)
    df.to_csv(RESULTS_DIR / "coarse_grid_results.csv", index=False)

    show = df.copy()
    for col in ("estimate", "true", "error", "abs_error"):
        show[col] = show[col].map(lambda v: f"{v:,.0f}")
    show["pct_error"] = show["pct_error"].map(lambda v: f"{v:.3f}")
    pd.set_option("display.width", 250)
    print(show.to_string(index=False))

    targets = sorted(df["year"].unique())
    fig, axes = plt.subplots(1, len(targets), figsize=(4 * len(targets), 3.6), sharey=True)
    for ax, year in zip(axes, targets):
        sub = df[df["year"] == year]
        for method, marker in (("forward", "o"), ("backward", "s")):
            line = sub[sub["method"] == method].sort_values("degree")
            ax.plot(line["degree"], line["pct_error"], marker=marker, label=method)
        ax.set_yscale("log")
        ax.set_xticks(sorted(df["degree"].unique()))
        ax.set_title(f"Estimate for {year}")
        ax.set_xlabel("polynomial degree")
        ax.grid(True, alpha=0.3)
    axes[0].set_ylabel("absolute error (% of true count)")
    axes[0].legend()
    fig.suptitle("Coarse-grid test: nodes 1950, 1970, 1990, 2010 (h = 20)")
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "figures" / "coarse_grid_error.png", dpi=150)
    print("\nSaved results/coarse_grid_results.csv and results/figures/coarse_grid_error.png")


if __name__ == "__main__":
    main()
