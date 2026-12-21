"""Validation Results: saved experiment outputs from results/, plus full regeneration."""
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

import src.run_all as run_all  # noqa: E402
from ui import services as svc  # noqa: E402
from ui.components import csv_download, guarded, page_header, saved_result, show_table  # noqa: E402

log = logging.getLogger("population_studio")

page_header("Validation Results",
            "The project's saved experiment outputs from results/. Visiting this page reads the "
            "CSV files; it never recomputes or alters them.")


def table(name, caption=None, height=None):
    df = saved_result(name)
    show_table(df, height=height or "auto")
    if caption:
        st.caption(caption)
    csv_download(df, name, f"Download {name}", key=f"dl_{name}")
    return df


tabs = st.tabs(["A · Coarse grid (fixed windows)", "B · Coarse grid (target-local)",
                "C · Official estimates", "D · Spline & exponential",
                "E · Truncation error"])

with tabs[0]:
    st.markdown("Every other census is kept (1950, 1970, 1990, 2010; h = 20 years) and the "
                "skipped censuses are estimated. Forward windows start at 1950 and backward "
                "windows end at 2010.")
    with guarded("loading the coarse-grid summary"):
        table("coarse_grid_summary.csv", "Mean absolute % error per task, formula and degree.")
    with guarded("loading the coarse-grid results"), st.expander("All coarse-grid estimates"):
        table("coarse_grid_results.csv", height=320)

with tabs[1]:
    st.markdown("Supplementary test: for each held-out census, every window of kept nodes that "
                "brackets the target is used. At degree 2, 1980 has two valid windows, so two "
                "summaries are reported.")
    with guarded("loading the target-local results"):
        local = saved_result("coarse_grid_local_window_results.csv")
        window_cases, balanced = svc.local_window_summaries(local)
        a, b = st.columns(2)
        with a:
            st.markdown("**Target-balanced MAPE** (average over windows within each target "
                        "year, then over target years)")
            show_table(balanced)
        with b:
            st.markdown("**Mean across valid window cases** (each window counts once)")
            show_table(window_cases)
        st.caption("The two summaries differ only at degree 2, where 1980 contributes two "
                   "window cases. Summaries are computed from the saved CSV by the project's "
                   "coarse_grid_local_summaries().")
        with st.expander("All target-local window cases"):
            table("coarse_grid_local_window_results.csv")

with tabs[2]:
    st.markdown("July 1 estimates for the 63 non-census years 1951–2019 compared with the "
                "Census Bureau's annual estimates (x = year + 0.25). The 1981–2019 period is "
                "reported separately because the 1950–1979 official figures include Armed "
                "Forces overseas while the census counts do not. The official series is an "
                "external reference, but it is reconciled with the census benchmarks, so the "
                "comparison is not fully independent.")
    with guarded("loading the official comparison metrics"):
        metrics = saved_result("official_comparison_metrics.csv")
        period = st.radio("Period", sorted(metrics["period"].unique()), horizontal=True,
                          key="val_period")
        sub = metrics[metrics["period"] == period]
        show_table(sub)
        csv_download(metrics, "official_comparison_metrics.csv",
                     "Download official_comparison_metrics.csv", key="dl_ocm")
    with guarded("loading the official comparison"), st.expander("Year-by-year comparison"):
        comp = saved_result("official_comparison.csv")
        methods = sorted(comp["method"].unique())
        pick = st.selectbox("Method", methods, key="val_method")
        view = comp[comp["method"] == pick]
        if view["degree"].notna().any():
            deg = st.select_slider("Degree", sorted(view["degree"].dropna().unique().astype(int)),
                                   value=3, key="val_degree")
            view = view[view["degree"] == deg]
        show_table(view, height=320)
        csv_download(comp, "official_comparison.csv", "Download official_comparison.csv",
                     key="dl_oc")

with tabs[3]:
    st.markdown("Cubic splines (not-a-knot, natural) and the exponential growth model on the "
                "same coarse-grid test and the same official comparison.")
    with guarded("loading the comparison-method results"):
        table("coarse_grid_other_methods.csv", "Coarse grid (kept 1950, 1970, 1990, 2010).")
        metrics = saved_result("official_comparison_metrics.csv")
        other = metrics[metrics["method"] != "Newton"]
        st.markdown("**Against official July 1 estimates**")
        show_table(other)
        table("exponential_fit.csv", "Exponential fit: P(x) = A·exp(k(x − 1950)).")

with tabs[4]:
    st.markdown("Actual error of local Newton estimates against official July 1 values, "
                "compared with the next omitted Newton term and a derivative-form heuristic. "
                "Neither estimate exists at degree 7 (no 8th difference), so those cells are "
                "blank on purpose. The heuristic is an order-of-magnitude estimate, not a "
                "rigorous bound.")
    with guarded("loading the truncation summary"):
        table("truncation_summary.csv")
    with guarded("loading the truncation analysis"), st.expander("All truncation rows"):
        table("truncation_analysis.csv", height=320)

st.divider()
st.subheader("Regenerate All Experiments")
st.warning("This runs the full pipeline `src.run_all.main()`. Every CSV in results/ and every "
           "figure in results/figures/ will be rewritten. The source datasets in data/ and the "
           "raw Census Bureau files are only read, never modified.", icon=":material/warning:")
confirm = st.checkbox("I understand that the saved results and figures will be refreshed.",
                      key="regen_confirm")
if st.button("Regenerate All Experiments", type="primary", disabled=not confirm,
             icon=":material/autorenew:", key="regen_run"):
    with st.status("Running src.run_all.main() …", expanded=True) as status:
        try:
            run_all.main()
        except Exception:
            log.exception("experiment regeneration failed")
            status.update(label="Regeneration failed", state="error")
            st.error("The experiment pipeline failed. The details were written to the "
                     "application log in the terminal; the previous files may be partly "
                     "updated.", icon=":material/report:")
        else:
            st.cache_data.clear()
            status.update(label="All experiments regenerated", state="complete")
            st.session_state["regen_done"] = True
            st.rerun()
if st.session_state.pop("regen_done", False):
    st.success("All experiments were regenerated. Tables and figures now show the new files.",
               icon=":material/check_circle:")
