"""Reports & About: project description, team, sources, limitations and downloads."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from ui import services as svc  # noqa: E402
from ui.components import file_download, page_header  # noqa: E402
from ui.paths import DATA_DIR  # noqa: E402

page_header("Reports & Project Information",
            "Project 22: Estimating Population Between Census Years.")

a, b = st.columns([1.6, 1])
with a:
    st.subheader("Project")
    st.markdown(
        "The US census gives exact counts only once a decade. This project treats the eight "
        "decennial counts (April 1, 1950–2020, h = 10 years) as samples of a smooth function and "
        "estimates the population in between with Newton's forward and backward difference "
        "formulas, then projects past 2020 and measures how far the projections can be trusted.")
    st.subheader("Problem statement")
    st.markdown(
        "Given the census counts y₀, …, y₇ at xᵢ = 1950 + 10i, estimate P(x) for every year "
        "1950–2020 and for 2021, 2023 and 2025 with Newton's formulas; measure each estimate's "
        "error against an external reference; and find how far a projection past 2020 can be "
        "trusted.")
    st.subheader("Objectives")
    st.markdown(
        "1. Implement the finite difference table and both Newton formulas without library "
        "shortcuts.\n"
        "2. Produce a year-by-year population series for 1950–2020.\n"
        "3. Validate it with a coarse-grid test, the official annual estimates, a cubic spline "
        "and an exponential growth model.\n"
        "4. Study the truncation error and the effect of polynomial degree.\n"
        "5. Study how the projection error grows 1, 3 and 5 years beyond 2020.")
with b:
    with st.container(border=True):
        st.subheader("Team")
        st.markdown("- Talha Naveed\n- Arham Jan\n- Abdul Qayyum")
        st.caption("Numerical Analysis Lab · Project 22")
    with st.container(border=True):
        st.subheader("Mathematical methods")
        st.markdown(
            "- Finite difference table (hand-built)\n"
            "- Newton forward interpolation\n"
            "- Newton backward interpolation\n"
            "- Local Newton windows (degree 1–7)\n"
            "- Cubic splines: not-a-knot, natural\n"
            "- Least-squares exponential growth\n"
            "- Next-term and derivative-form truncation estimates")

st.subheader("Census data sources")
st.markdown(
    "- **Decennial census counts** (`data/census_decennial.csv`): US resident population, "
    "50 states + DC, April 1 of each census year, from the US Census Bureau.\n"
    "- **Official annual estimates** (`data/official_estimates.csv`): July 1 estimates built by "
    "`python -m src.build_official_estimates` from the original Census Bureau files in "
    "`data/raw/`: historical national estimates (1950–1989), intercensal series (1990–2019) "
    "and Vintage 2025 postcensal estimates (2020–2025).\n"
    "- Full provenance, URLs and known differences are in `data/SOURCES.md`.")

st.subheader("Methodological limitations")
st.markdown(
    "1. Only eight data points: no rigorous error bound, and no truncation estimate for "
    "degree 7.\n"
    "2. The 1950–1979 official estimates include Armed Forces overseas, so that comparison is "
    "not like-for-like; 1981–2019 metrics are reported separately.\n"
    "3. The official estimates are external but not fully independent: intercensal series are "
    "reconciled with the same decennial counts.\n"
    "4. The official values are themselves estimates; 2021–2025 come from one postcensal "
    "vintage and will be revised.\n"
    "5. The extrapolation study has three target years, all affected by the post-2020 shock.\n"
    "6. The 1970 and 1980 counts exist in slightly different published versions (0.04% and "
    "0.002%).\n"
    "7. July 1 is approximated as x = year + 0.25 (the 91-day gap after April 1).\n"
    "8. The optional Pakistan divided-difference extension was not done.")

st.subheader("Interactive application")
st.markdown(
    "This browser interface is an application-level enhancement added after the numerical "
    "project was completed; the original proposal did not require a GUI. Every number shown "
    "is computed by the existing `src/` functions or read from the saved `results/` files. The "
    "command-line workflow (`python -m src.run_all`, …) is unchanged.")

st.subheader("Downloads")
c1, c2 = st.columns(2)
with c1:
    st.markdown("**Report**")
    file_download(svc.report_path("Project_Report.pdf"), "Project report (PDF)",
                  "application/pdf")
    file_download(svc.report_path("Project_Report.md"), "Project report (Markdown)",
                  "text/markdown")
    file_download(svc.report_path("VIVA_PREPARATION.md"), "Viva preparation notes",
                  "text/markdown")
    file_download(DATA_DIR / "SOURCES.md", "Data sources (SOURCES.md)", "text/markdown",
                  key="dl_sources")
with c2:
    st.markdown("**Experiment results (CSV)**")
    for name, label in [
        ("annual_estimates.csv", "Annual estimates 1950–2020"),
        ("difference_table.csv", "Finite difference table"),
        ("coarse_grid_results.csv", "Coarse-grid results"),
        ("official_comparison_metrics.csv", "Official comparison metrics"),
        ("extrapolation_results.csv", "Extrapolation results"),
        ("truncation_summary.csv", "Truncation summary"),
        ("metrics_summary.csv", "Metrics summary"),
    ]:
        file_download(svc.result_path(name), label, "text/csv", key=f"dl_res_{name}")
