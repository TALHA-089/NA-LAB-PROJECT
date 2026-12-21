"""Interpolation Calculator: one estimate with a chosen method, degree and window."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from ui import services as svc  # noqa: E402
from ui.components import guarded, page_header, result_card, tag  # noqa: E402

page_header("Interpolation Calculator",
            "Choose a target date, a numerical method and a polynomial degree; the estimate "
            "is computed by the project's own Newton, spline and exponential functions.")

years, pop = svc.census()
n_max = len(years) - 1

with st.container(border=True):
    left, mid, right = st.columns([1.1, 1.4, 1.3])
    with left:
        year = st.number_input("Target year", min_value=svc.MIN_YEAR, max_value=svc.MAX_YEAR,
                               value=1985, step=1, key="calc_year",
                               help=f"Whole years {svc.MIN_YEAR}–{svc.MAX_YEAR}.")
        ref_date = st.segmented_control("Reference date", svc.REFERENCE_DATES,
                                        default="April 1", key="calc_ref",
                                        help="April 1 = census day (x = year). July 1 = official "
                                             "estimate date (x = year + 0.25).")
    with mid:
        method = st.selectbox("Numerical method", list(svc.METHODS),
                              format_func=svc.METHODS.get, key="calc_method")
        is_newton = method in svc.NEWTON_METHODS
        degree = st.slider("Polynomial degree", 1, n_max, 3, key="calc_degree",
                           disabled=not is_newton,
                           help="Number of censuses used = degree + 1. Only for Newton methods.")
    with right:
        start = end = None
        if method == "newton_local":
            st.markdown("**Window**")
            st.caption("Chosen automatically: the degree + 1 censuses nearest the target "
                       "(shifted inwards at the ends of the table). Forward formula in the first "
                       "half of the table, backward formula in the second half.")
        elif method == "newton_forward":
            starts = svc.valid_forward_starts(degree)
            try:
                default = svc.default_window(year, ref_date or "April 1", degree)[0]
            except svc.InputError:
                default = starts[0]
            start = st.selectbox("Window starts at census (x₀)", starts,
                                 index=starts.index(default) if default in starts else 0,
                                 format_func=lambda i: f"{int(years[i])}  →  window "
                                 f"{int(years[i])}–{int(years[i + degree])}",
                                 key=f"calc_start_{degree}")
        elif method == "newton_backward":
            ends = svc.valid_backward_ends(degree)
            try:
                default = svc.default_window(year, ref_date or "April 1", degree)[1]
            except svc.InputError:
                default = ends[-1]
            end = st.selectbox("Window ends at census (xₙ)", ends,
                               index=ends.index(default) if default in ends else len(ends) - 1,
                               format_func=lambda i: f"{int(years[i])}  →  window "
                               f"{int(years[i - degree])}–{int(years[i])}",
                               key=f"calc_end_{degree}")
        else:
            st.markdown("**Window**")
            st.caption("Global method: all eight censuses are used.")
    run = st.button("Calculate", type="primary", icon=":material/play_arrow:",
                    key="calc_run")

with st.expander("April 1 vs July 1: why the reference date matters"):
    st.markdown(
        "Decennial census counts refer to **April 1** of the census year, so the Newton "
        "variable is x = year on census day. The Census Bureau's official annual estimates "
        "refer to **July 1**. The project measures x in years from April 1, so July 1 of year "
        "Y is approximated by **x = Y + 0.25** (91 of 365 days). An April 1 estimate is about "
        "three months of growth (roughly 0.2–0.4%) below a July 1 value, so the two must not "
        "be compared directly.")

if run:
    st.session_state["calc_result"] = None
    with guarded("the calculation"):
        if ref_date is None:
            raise svc.InputError("Select a reference date (April 1 or July 1).")
        st.session_state["calc_result"] = svc.calculate(
            method, year, ref_date, degree=degree if is_newton else None, start=start, end=end)

est = st.session_state.get("calc_result")
if est is not None:
    date_text = f"{est.reference_date}, {est.year}"
    if est.is_extrapolation:
        st.warning(
            f"**Extrapolation.** {date_text} (x = {est.x:.2f}) lies beyond the last census "
            f"(April 1, {int(years[-1])}). This is a projection outside the data range and "
            "is much less reliable than interpolation. High-degree polynomials diverge outside "
            "their nodes: the product t(t+1)…(t+m−1) and the large high-order differences "
            "grow quickly, so each extra term can move the projection by millions.",
            icon=":material/warning:")
    elif est.classification == "outside window":
        st.info(f"The target lies inside the census range but outside the chosen window "
                f"{est.window[0]}–{est.window[1]}, so this polynomial is being extrapolated "
                "beyond its own nodes. Choose a window that brackets the target for a true "
                "interpolation.", icon=":material/info:")

    label = {"interpolation": "Interpolated estimate", "extrapolation": "Extrapolated projection",
             "census count": "Method value at a census date",
             "outside window": "Estimate (outside chosen window)"}[est.classification]
    meta = f" {est.method_label}"
    if est.degree:
        meta += f" · degree {est.degree}"
    meta += f" · {date_text} (x = {est.x:.2f})"
    result_card(label, f"{svc.fmt_pop(est.value)} persons", meta, tag(est.classification))

    cols = st.columns(3)
    with cols[0]:
        if est.census_count is not None:
            st.metric("Actual census count (April 1)", svc.fmt_pop(est.census_count),
                      delta=f"{svc.fmt_signed(est.value - est.census_count)} vs method",
                      delta_color="off")
        else:
            st.metric("Actual census count", "—",
                      help="Census counts exist only for April 1 of 1950, 1960, …, 2020.")
    with cols[1]:
        if est.official is not None:
            st.metric("Official Census Bureau estimate (July 1)",
                      svc.fmt_pop(est.official["value"]),
                      help=f"{est.official['series']}. Universe: "
                           f"{est.official['universe_label']}. A reference series, not exact "
                           "ground truth.")
        else:
            st.metric("Official Census Bureau estimate", "—")
    with cols[2]:
        if est.official is not None and est.reference_date == "July 1":
            err = est.value - est.official["value"]
            st.metric("Difference from official (same date)", svc.fmt_signed(err),
                      delta=f"{100 * abs(err) / est.official['value']:.3f}% absolute",
                      delta_color="off")
        elif est.official is not None:
            st.metric("Difference from official", "not compared",
                      help="The official value is for July 1 and this estimate is for April 1. "
                           "Switch the reference date to July 1 to compare like with like.")
        else:
            st.metric("Difference from official", "—")

    if est.official is not None and est.official["universe"] != "resident":
        st.caption(f"Note: the official {est.year} figure covers the "
                   f"{est.official['universe_label'].lower()}; census counts cover the resident "
                   "population only, so part of the difference is a definition difference.")

    st.subheader("How it was computed")
    a, b = st.columns([1.3, 1])
    with a:
        st.latex(svc.formula_latex(est))
        details = {"Method": est.method_label,
                   "Target": f"{date_text}  (x = {est.x:.2f})",
                   "Census window used": " · ".join(str(y) for y in est.window_years)}
        if est.degree:
            details["Polynomial degree m"] = str(est.degree)
            details["Formula"] = f"Newton {est.formula} difference formula"
            details[f"{est.position_symbol}"] = f"{est.position:.4f}"
        if est.next_term is not None:
            details["Next omitted term"] = svc.fmt_signed(est.next_term)
        details["Classification"] = {"interpolation": "Interpolation",
                                     "extrapolation": "Extrapolation (outside census range)",
                                     "census count": "Census date",
                                     "outside window": "Outside chosen window"}[
                                         est.classification]
        st.dataframe(pd.DataFrame(details.items(), columns=["Item", "Value"]),
                     hide_index=True, width="stretch")
        for note in est.notes:
            st.caption(note)
    with b:
        if est.differences is not None:
            st.markdown("**Finite differences used as coefficients**")
            diffs = est.differences.copy()
            diffs["Value"] = diffs["Value"].round().astype("int64")
            st.dataframe(diffs, hide_index=True, width="stretch",
                         column_config={"Value": st.column_config.NumberColumn(
                             "Value", format="localized")})
        else:
            st.info("This method does not use Newton finite differences. See the Difference "
                    "Table page for the full table.", icon=":material/info:")
