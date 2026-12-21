"""Dashboard: dataset summary, overview chart, methodology and quick navigation."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from ui import services as svc  # noqa: E402
from ui.charts import overview_chart  # noqa: E402
from ui.components import guarded, page_header  # noqa: E402

page_header("Population Interpolation Studio",
            "Explore, calculate and compare numerical population estimates using Newton's "
            "interpolation techniques.")

with guarded("loading the census data"):
    years, pop = svc.census()
    off = svc.official()

    c = st.columns(5)
    c[0].metric("Census observations", f"{len(years)}", help="Decennial census counts in "
                "data/census_decennial.csv")
    c[1].metric("First census", f"{int(years[0])}", help=f"April 1, {int(years[0])}: "
                f"{svc.fmt_pop(pop[0])} persons")
    c[2].metric("Last census", f"{int(years[-1])}", help=f"April 1, {int(years[-1])}: "
                f"{svc.fmt_pop(pop[-1])} persons")
    c[3].metric("Census spacing h", f"{int(years[1] - years[0])} years")
    c[4].metric("Numerical methods", f"{len(svc.METHODS)}",
                help="; ".join(svc.METHODS.values()))

    st.subheader("US population: census counts, Newton polynomials and official estimates")
    chart = overview_chart(svc.overview_curves(), years, pop, off)
    st.altair_chart(chart, width="stretch")
    st.caption(
        f"Black points are the {len(years)} decennial census counts (April 1). Lines are "
        "Newton polynomials evaluated by the project's `newton_local` (degree 3, four nearest "
        "censuses) and `newton_forward` (degree 7, all censuses). Grey points are the Census "
        f"Bureau's annual estimates for July 1, {int(off['year'].min())}–"
        f"{int(off['year'].max())}, plotted at x = year + 0.25. They are a reference series, "
        "not exact ground truth; before 1980 they include Armed Forces overseas, unlike the "
        "census counts.")

st.subheader("Methodology")
steps = [
    ("1. Census data ingestion", "Eight April 1 census counts, 1950–2020, plus official "
     "July 1 estimates, loaded and validated by src/data_loader.py."),
    ("2. Finite differences", "A hand-built triangular table Δᵏyᵢ (src/differences.py) "
     "supplies every Newton coefficient."),
    ("3. Newton interpolation", "Forward and backward formulas, and a local window of the "
     "nearest censuses (src/newton.py)."),
    ("4. Validation", "Coarse-grid tests (hide every other census) and comparison with "
     "official annual estimates (src/experiments.py)."),
    ("5. Alternative methods", "Cubic splines (not-a-knot and natural) and a least-squares "
     "exponential growth model for comparison."),
    ("6. Extrapolation & error", "Backward projection to 2021–2025, next-term truncation "
     "estimates and error metrics (src/error_analysis.py)."),
]
cols = st.columns(3)
for i, (title, text) in enumerate(steps):
    with cols[i % 3]:
        st.markdown(f'<div class="pis-step"><b>{title}</b><p>{text}</p></div>',
                    unsafe_allow_html=True)
        st.write("")

st.subheader("Open a module")
links = [
    ("pages/2_Interpolation_Calculator.py", "Interpolation Calculator", ":material/calculate:",
     "Estimate any year 1950–2025 with a chosen method and degree."),
    ("pages/3_Difference_Table.py", "Difference Table", ":material/table_chart:",
     "The full finite difference triangle of the census counts."),
    ("pages/4_Method_Comparison.py", "Method Comparison", ":material/compare_arrows:",
     "All seven estimators side by side for one target date."),
    ("pages/5_Extrapolation.py", "Extrapolation", ":material/trending_up:",
     "Backward projections past 2020 against Vintage 2025."),
    ("pages/6_Validation_Results.py", "Validation Results", ":material/fact_check:",
     "Coarse-grid, official-estimate and truncation experiments."),
    ("pages/7_Visualizations.py", "Visualizations", ":material/bar_chart:",
     "The four scientific figures of the report."),
    ("pages/8_Reports_and_About.py", "Reports & About", ":material/description:",
     "Report downloads, team, data sources and limitations."),
]
cols = st.columns(4)
for i, (page, label, icon, text) in enumerate(links):
    with cols[i % 4]:
        with st.container(border=True):
            st.page_link(page, label=label, icon=icon)
            st.caption(text)
