"""Write the Markdown tables used in report/Project_Report.md from the saved results.

Run from the project root after src.run_all:  python -m src.report_tables
Output: report/generated_tables.md (every number in the report's tables comes from here).
"""
from pathlib import Path

import numpy as np
import pandas as pd

from src.experiments import coarse_grid_local_summaries

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"


def persons(v):
    return "" if pd.isna(v) else f"{v:,.0f}"


def pct(v, d=3):
    return "" if pd.isna(v) else f"{v:.{d}f}"


def md(df):
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(str(r[c]) for c in cols) + " |")
    return "\n".join(lines)


def main():
    out = []
    t = pd.read_csv(RES / "difference_table.csv")
    t = t.map(lambda v: persons(v) if isinstance(v, float) else v)
    out += ["## Difference table", md(t)]

    a = pd.read_csv(RES / "annual_estimates.csv")
    sel = a[a["year"].isin([1950, 1955, 1965, 1975, 1985, 1995, 2005, 2015, 2019, 2020])].copy()
    sel = pd.DataFrame({"Year (Apr 1)": sel["year"], "Type": sel["value_type"],
                        "Local cubic Newton": sel["newton_estimate"].map(persons),
                        "Formula": sel["newton_formula"], "Window": sel["window"],
                        "Degree-7 Newton": sel["newton_degree7_estimate"].map(persons)})
    out += ["## Annual estimates (selection)", md(sel)]

    c = pd.read_csv(RES / "coarse_grid_results.csv")
    c = pd.DataFrame({"Held-out year": c["year"], "Task (vs kept range)": c["task"],
                      "Formula": c["method"], "Degree": c["degree"],
                      "Target inside window": c["inside_window"].map({True: "yes", False: "no"}),
                      "Estimate": c["estimate"].map(persons),
                      "Census count": c["true"].map(persons), "Signed error": c["error"].map(persons),
                      "Abs % error": c["pct_error"].map(pct)})
    out += ["## Coarse grid", md(c)]
    s = pd.read_csv(RES / "coarse_grid_summary.csv")
    s["MAE"] = s["MAE"].map(persons)
    s["MAPE_pct"] = s["MAPE_pct"].map(pct)
    s["max_pct_error"] = s["max_pct_error"].map(pct)
    out += ["## Coarse grid summary", md(s)]
    lw = pd.read_csv(RES / "coarse_grid_local_window_results.csv")
    lw_tab = pd.DataFrame({"Held-out year": lw["year"], "Task": lw["task"], "Degree": lw["degree"],
                           "Window": lw["window"],
                           "Target inside window": lw["target_inside_window"].map(
                               {True: "yes", False: "no"}),
                           "Forward": lw["forward_estimate"].map(persons),
                           "Backward": lw["backward_estimate"].map(persons),
                           "Census count": lw["true"].map(persons),
                           "Signed error": lw["error"].map(persons),
                           "Abs % error": lw["pct_error"].map(pct)})
    out += ["## Coarse grid local windows", md(lw_tab)]
    window_cases, target_balanced = coarse_grid_local_summaries(lw)
    for title, summary in (("Coarse grid local windows summary", window_cases),
                           ("Coarse grid local windows target-balanced summary",
                            target_balanced)):
        summary = summary.copy()
        summary["MAE"] = summary["MAE"].map(persons)
        summary["MAPE_pct"] = summary["MAPE_pct"].map(pct)
        summary["max_pct_error"] = summary["max_pct_error"].map(pct)
        out += [f"## {title}", md(summary)]
    o = pd.read_csv(RES / "coarse_grid_other_methods.csv")
    o = pd.DataFrame({"Held-out year": o["year"], "Task": o["task"], "Method": o["method"],
                      "Estimate": o["estimate"].map(persons), "Abs % error": o["pct_error"].map(pct)})
    out += ["## Coarse grid other methods", md(o)]

    m = pd.read_csv(RES / "official_comparison_metrics.csv")
    m["Method"] = np.where(m["method"] == "Newton", "Newton local, degree " +
                           m["degree"].fillna(0).astype(int).astype(str), m["method"])
    m = pd.DataFrame({"Period": m["period"], "Method": m["Method"], "n": m["n"],
                      "Mean signed error": m["mean_signed_error"].map(persons),
                      "MAE": m["MAE"].map(persons), "RMSE": m["RMSE"].map(persons),
                      "MAPE %": m["MAPE_pct"].map(pct), "Max abs %": m["max_abs_pct_error"].map(pct)})
    out += ["## Official comparison metrics", md(m)]

    e = pd.read_csv(RES / "extrapolation_results.csv")
    e["Method"] = np.where(e["degree"].notna(), e["method"] + " deg " +
                           e["degree"].fillna(0).astype(int).astype(str), e["method"])
    e = pd.DataFrame({"July 1 of": e["target_year"], "t": e["t"].map(lambda v: f"{v:.3f}"),
                      "Method": e["Method"], "Estimate": e["estimate"].map(persons),
                      "Official (V2025)": e["official"].map(persons),
                      "Signed error": e["signed_error"].map(persons),
                      "Abs % error": e["abs_pct_error"].map(pct),
                      "Next omitted term": e["next_term_estimate"].map(persons)})
    out += ["## Extrapolation", md(e)]

    tr = pd.read_csv(RES / "truncation_summary.csv")
    tr = tr.map(lambda v: persons(v) if isinstance(v, float) else v)
    out += ["## Truncation summary", md(tr)]

    x = pd.read_csv(RES / "exponential_fit.csv").iloc[0]
    out += ["## Exponential fit",
            f"A = {persons(x['A_population_at_1950'])}, k = {x['k_per_year']:.6f} per year, "
            f"annual growth = {x['annual_growth_pct']:.3f}%, doubling time = "
            f"{x['doubling_time_years']:.1f} years"]
    (ROOT / "report").mkdir(exist_ok=True)
    (ROOT / "report" / "generated_tables.md").write_text("\n\n".join(out) + "\n")
    print("Wrote report/generated_tables.md")


if __name__ == "__main__":
    main()
