"""Method Comparison: seven estimators for one target date."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from ui import services as svc  # noqa: E402
from ui.charts import comparison_chart  # noqa: E402
from ui.components import csv_download, guarded, page_header  # noqa: E402

page_header("Method Comparison",
            "Seven estimators evaluated at the same target date by the project's own functions.")

labels = [s[0] for s in svc.COMPARISON_SUITE]
with st.container(border=True):
    a, b, c = st.columns([1, 1, 1.4])
    year = a.number_input("Target year", min_value=svc.MIN_YEAR, max_value=svc.MAX_YEAR,
                          value=1995, step=1, key="cmp_year")
    ref_date = b.segmented_control("Reference date", svc.REFERENCE_DATES, default="July 1",
                                   key="cmp_ref")
    baseline = c.selectbox("Baseline for “difference between methods”", labels,
                           index=labels.index("Newton local, degree 3"), key="cmp_base")

with guarded("the method comparison"):
    if ref_date is None:
        raise svc.InputError("Select a reference date (April 1 or July 1).")
    df = svc.compare_methods(year, ref_date, baseline)
    x = svc.x_value(year, ref_date)
    ref = svc.official_reference(int(year))
    if x > svc.census()[0][-1]:
        st.warning(f"{ref_date}, {year} is beyond the last census (April 1, 2020): every row "
                   "below is an extrapolation.", icon=":material/warning:")

    m = st.columns(3)
    m[0].metric("Target", f"{ref_date}, {int(year)}", help=f"x = {x:.2f}")
    m[1].metric("Spread between methods",
                svc.fmt_pop(df["Estimated population"].max() - df["Estimated population"].min()),
                help="Largest minus smallest estimate.")
    if ref is not None:
        m[2].metric("Official reference (July 1)", svc.fmt_pop(ref["value"]),
                    help=f"{ref['series']}; {ref['universe_label']}.")
    else:
        m[2].metric("Official reference", "—")

    show = df.drop(columns=["Official reference (July 1)"], errors="ignore")
    int_cols = [c for c in show.columns if c not in ("Method", "Classification",
                                                     "Absolute % error")]
    for col in int_cols:
        show[col] = show[col].round().astype("int64")
    config = {col: st.column_config.NumberColumn(col, format="localized") for col in int_cols}
    config["Absolute % error"] = st.column_config.NumberColumn(format="%.3f%%")
    st.dataframe(show, hide_index=True, width="stretch", column_config=config)

    if ref is not None and ref_date == "July 1":
        st.caption("Errors are estimate − official July 1 estimate. The official series is a "
                   "reference, not exact ground truth.")
        if ref["universe"] != "resident":
            st.caption(f"Before 1980 the official series covers the "
                       f"{ref['universe_label'].lower()}, while the census counts cover residents "
                       "only; part of each error is this definition difference.")
        chart = comparison_chart(df, "Signed error", "Signed error vs official (persons)")
    else:
        if ref is not None:
            st.info("An official estimate exists for this year, but it refers to July 1. Errors "
                    "are only computed when the target is also July 1, so the dates match.",
                    icon=":material/info:")
        chart = comparison_chart(df, "Difference from baseline",
                                 f"Difference from {baseline} (persons)")
    st.altair_chart(chart, width="stretch")
    csv_download(df, f"method_comparison_{int(year)}_{ref_date.replace(' ', '')}.csv",
                 "Download comparison as CSV")

st.markdown(
    "**Interpolation skill is not extrapolation skill.** A method that tracks the official "
    "series closely between censuses can be the worst choice beyond 2020: the degree-7 "
    "polynomial passes through every census yet diverges within a few years, and a spline "
    "simply continues its last cubic piece. Use the Extrapolation page to see this directly.")
