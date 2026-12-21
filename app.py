"""Population Interpolation Studio: interactive UI for Numerical Analysis Project 22.

Launch from the project root:
    python -m streamlit run app.py

The app is a front end to the numerical engine in src/; it never re-implements the
interpolation algorithms. The command-line workflow (python -m src.run_all, ...) is
unchanged.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from ui.components import APP_NAME, inject_css, sidebar_brand  # noqa: E402

st.set_page_config(page_title=APP_NAME, page_icon=":material/insights:", layout="wide",
                   initial_sidebar_state="expanded")

PAGES = ROOT / "pages"


def page(file, url, title, icon, default=False):
    return st.Page(PAGES / file, url_path=url, title=title, icon=f":material/{icon}:",
                   default=default)


navigation = st.navigation({
    "Overview": [
        page("1_Dashboard.py", "dashboard", "Dashboard", "dashboard", default=True),
    ],
    "Calculate": [
        page("2_Interpolation_Calculator.py", "calculator", "Interpolation Calculator",
             "calculate"),
        page("3_Difference_Table.py", "difference-table", "Difference Table", "table_chart"),
        page("4_Method_Comparison.py", "comparison", "Method Comparison", "compare_arrows"),
        page("5_Extrapolation.py", "extrapolation", "Extrapolation", "trending_up"),
    ],
    "Results": [
        page("6_Validation_Results.py", "validation", "Validation Results", "fact_check"),
        page("7_Visualizations.py", "visualizations", "Visualizations", "bar_chart"),
        page("8_Reports_and_About.py", "reports", "Reports & About", "description"),
    ],
}, expanded=True)

inject_css()
sidebar_brand()
navigation.run()
st.sidebar.caption("Census counts: April 1. Official estimates: July 1 (x = year + 0.25).")
