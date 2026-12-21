"""Extrapolation Analysis: Newton backward projections past the 2020 census."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import streamlit as st  # noqa: E402

from ui import services as svc  # noqa: E402
from ui.charts import degree_error_chart  # noqa: E402
from ui.components import csv_download, guarded, page_header, saved_result, show_table  # noqa: E402

page_header("Extrapolation Analysis",
            "Newton backward projections from the 2020 census to July 1 of 2021, 2023 and 2025, "
            "compared with the official Vintage 2025 estimates.")

st.warning("Higher-degree global polynomials can produce unreliable extrapolation because "
           "high-order differences become increasingly influential outside the data range.",
           icon=":material/warning:")

with st.container(border=True):
    a, b = st.columns([1, 2])
    target = a.segmented_control("Target year (July 1)", svc.EXTRAPOLATION_TARGETS,
                                 default=2025, key="ext_target")
    degree = b.slider("Newton backward degree", 1, 7, 3, key="ext_degree",
                      help="The backward window ends at 2020 and uses degree + 1 censuses.")

with guarded("the extrapolation"):
    if target is None:
        raise svc.InputError("Select a target year.")
    df = svc.extrapolation(target)
    row = df[(df["method"] == "Newton backward") & (df["degree"] == degree)].iloc[0]
    st.caption(f"x = {target} + 0.25 = {target + 0.25:.2f};  t = (x − 2020)/10 = {row['t']:.3f}. "
               f"Window: {', '.join(str(1950 + 10 * i) for i in range(7 - degree, 8))}.")

    m = st.columns(2)
    m[0].metric(f"Newton backward projection, degree {degree}", svc.fmt_pop(row["estimate"]))
    m[1].metric("Official Vintage 2025 reference (July 1)", svc.fmt_pop(row["official"]))
    m = st.columns(3)
    m[0].metric("Signed error", svc.fmt_signed(row["signed_error"]))
    m[1].metric("Absolute error", svc.fmt_pop(row["abs_error"]))
    m[2].metric("Absolute % error", f"{row['abs_pct_error']:.3f}%")
    nxt = row["next_term_estimate"]
    st.caption("Next omitted term (degree "
               f"{degree + 1}): " + (svc.fmt_signed(nxt) if not np.isnan(nxt) else
                                      "not available — eight censuses have no 8th difference."))

    left, right = st.columns([1.15, 1])
    with left:
        st.markdown(f"**All Newton backward degrees, July 1 {target}**")
        st.altair_chart(degree_error_chart(df), width="stretch")
    with right:
        st.markdown("**Comparison methods (same target)**")
        other = df[df["method"] != "Newton backward"][
            ["method", "estimate", "signed_error", "abs_pct_error"]].copy()
        other.columns = ["Method", "Projection", "Signed error", "Abs % error"]
        for col in ("Projection", "Signed error"):
            other[col] = other[col].round().astype("int64")
        st.dataframe(other, hide_index=True, width="stretch", column_config={
            "Projection": st.column_config.NumberColumn(format="localized"),
            "Signed error": st.column_config.NumberColumn(format="localized"),
            "Abs % error": st.column_config.NumberColumn(format="%.3f%%")})
        st.caption("The spline continues its last cubic piece; the exponential model assumes "
                   "one constant growth rate. Neither is a forecasting model.")

    with st.expander("Full table for this target"):
        show_table(df)
        csv_download(df, f"extrapolation_{target}.csv", "Download this table as CSV",
                     key="ext_dl_target")

with guarded("loading results/extrapolation_results.csv"):
    saved = saved_result("extrapolation_results.csv")
    st.markdown("**Saved project results** (`results/extrapolation_results.csv`, all targets)")
    show_table(saved, height=260)
    csv_download(saved, "extrapolation_results.csv", "Download saved results CSV",
                 key="ext_dl_saved")

st.info("The official estimates are the Census Bureau's Vintage 2025 reference series. They "
        "are themselves modelled estimates (later vintages revise them), so they are a "
        "reference, not exact ground truth.", icon=":material/info:")
