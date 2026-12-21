"""Finite Difference Table: the complete triangle from difference_table_frame()."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from ui import services as svc  # noqa: E402
from ui.components import csv_download, guarded, page_header  # noqa: E402

page_header("Finite Difference Table",
            "The eight decennial census counts and every forward difference up to seventh "
            "order, built entry by entry by the project's difference_table_frame().")

with guarded("building the difference table"):
    st.subheader("Census observations (April 1)")
    census = svc.census_frame()
    st.dataframe(census, hide_index=True, width="stretch", column_config={
        "Census year": st.column_config.NumberColumn(format="%d"),
        "Population (census count)": st.column_config.NumberColumn(format="localized")})

    st.subheader("Triangular difference table")
    table = svc.finite_difference_frame()
    value_cols = [c for c in table.columns if c != "Year"]
    display = table.copy()
    for col in value_cols:
        display[col] = display[col].round().astype("Int64")   # blanks stay blank, not 0
    st.dataframe(display, hide_index=True, width="stretch", placeholder="", column_config={
        "Year": st.column_config.NumberColumn(format="%d"),
        **{c: st.column_config.NumberColumn(c, format="localized") for c in value_cols}})
    st.caption("Row i holds the forward differences Δᵏyᵢ that start at census year i. Column k "
               "has 8 − k entries; the cells below the triangle are empty because those "
               "differences do not exist (they are not zero). The last entry of each column is the "
               "backward difference ∇ᵏy₂₀₂₀ used by the backward formula.")
    csv_download(table.rename(columns={"Population y": "population"}),
                 "finite_difference_table.csv", "Download table as CSV")

st.subheader("Definition")
st.latex(r"\Delta y_i = y_{i+1} - y_i, \qquad "
         r"\Delta^{k+1} y_i = \Delta^{k} y_{i+1} - \Delta^{k} y_i")
st.latex(r"\nabla^{k} y_n = \Delta^{k} y_{n-k}")
st.markdown(
    "**Why the high-order differences matter.** The degree-m Newton polynomial uses the "
    "differences up to order m as its coefficients. For a smooth, slowly varying quantity the "
    "differences shrink as the order rises, so each extra term adds a small correction. Here "
    "they do not shrink: the population data contain irregular decade-to-decade changes "
    "(the post-war baby boom, changes in immigration), so the fourth to seventh differences "
    "alternate in sign and grow to tens of millions. A high-degree polynomial therefore "
    "oscillates between the nodes and, outside the data range, the large high-order terms "
    "are multiplied by fast-growing factors s(s−1)… or t(t+1)…, which is why degree 7 "
    "extrapolation fails badly while low-degree local polynomials stay stable.")
