"""Interactive Altair charts built only from backend output and saved results."""
from __future__ import annotations

import altair as alt
import pandas as pd

# Fixed colour per entity (validated categorical palette, light surface).
COLORS = {
    "Census count (April 1)": "#1b2140",
    "Newton local cubic": "#257de0",
    "Newton degree 7": "#f47230",
    "Official estimate (July 1 reference)": "#8a90a8",
}
AXIS = dict(labelColor="#5b6385", titleColor="#1b2140", gridColor="#e7e9f2",
            domainColor="#c9cde0", tickColor="#c9cde0")


def _style(chart):
    return (chart.configure_axis(**AXIS)
                 .configure_view(strokeWidth=0)
                 .configure_legend(labelColor="#1b2140", titleColor="#1b2140", orient="bottom",
                                   columns=2, labelLimit=320)
                 .properties(background="#ffffff"))


def overview_chart(curves: pd.DataFrame, census_years, census_pop, official: pd.DataFrame,
                   height: int = 420):
    """Census counts, Newton local cubic and degree-7 curves, official July 1 estimates."""
    long = curves.melt("x", var_name="Series", value_name="Population")
    off = pd.DataFrame({"x": official["year"] + 0.25, "Population": official["population"],
                        "Series": "Official estimate (July 1 reference)",
                        "Date": official["reference_date"]})
    cen = pd.DataFrame({"x": census_years, "Population": census_pop,
                        "Series": "Census count (April 1)",
                        "Date": [f"{int(y)}-04-01" for y in census_years]})
    domain = list(COLORS)
    color = alt.Color("Series:N", scale=alt.Scale(domain=domain, range=list(COLORS.values())),
                      title=None)
    x = alt.X("x:Q", title="Year (April 1 = whole year, July 1 = year + 0.25)",
              scale=alt.Scale(domain=[1948, 2027]), axis=alt.Axis(format="d"))
    y = alt.Y("Population:Q", title="US population",
              scale=alt.Scale(zero=False), axis=alt.Axis(format="~s"))
    tip = [alt.Tooltip("Series:N"), alt.Tooltip("x:Q", title="x", format=".2f"),
           alt.Tooltip("Population:Q", format=",.0f")]
    lines = alt.Chart(long).mark_line(strokeWidth=2).encode(
        x=x, y=y, color=color, tooltip=tip,
        strokeDash=alt.condition(alt.datum.Series == "Newton degree 7",
                                 alt.value([6, 3]), alt.value([1, 0])))
    off_pts = alt.Chart(off).mark_circle(size=34, opacity=0.85).encode(
        x=x, y=y, color=color, tooltip=tip + [alt.Tooltip("Date:N", title="Reference date")])
    cen_pts = alt.Chart(cen).mark_point(size=110, filled=True, stroke="#ffffff",
                                        strokeWidth=2).encode(
        x=x, y=y, color=color, tooltip=tip + [alt.Tooltip("Date:N", title="Census date")])
    return _style((off_pts + lines + cen_pts).properties(height=height).interactive(bind_y=False))


def comparison_chart(df: pd.DataFrame, value_col: str, title: str, height: int = 320):
    """Horizontal diverging bars of a signed difference per method."""
    data = df[["Method", value_col, "Estimated population"]].copy()
    data["Direction"] = data[value_col].apply(lambda v: "Above" if v >= 0 else "Below")
    bars = alt.Chart(data).mark_bar(cornerRadiusEnd=4, height=18).encode(
        y=alt.Y("Method:N", sort=None, title=None, axis=alt.Axis(labelLimit=260)),
        x=alt.X(f"{value_col}:Q", title=title, axis=alt.Axis(format="~s")),
        color=alt.Color("Direction:N", scale=alt.Scale(domain=["Above", "Below"],
                                                       range=["#4f46e5", "#f47230"]),
                        title=None),
        tooltip=[alt.Tooltip("Method:N"),
                 alt.Tooltip("Estimated population:Q", format=",.0f"),
                 alt.Tooltip(f"{value_col}:Q", format="+,.0f")])
    rule = alt.Chart(pd.DataFrame({"z": [0]})).mark_rule(color="#1b2140").encode(x="z:Q")
    return _style((bars + rule).properties(height=height))


def degree_error_chart(df: pd.DataFrame, height: int = 300):
    """Absolute % error of Newton backward extrapolation against degree (log scale)."""
    data = df[df["method"] == "Newton backward"].copy()
    data["Degree"] = data["degree"].astype(int)
    line = alt.Chart(data).mark_line(color="#4f46e5", strokeWidth=2).encode(
        x=alt.X("Degree:O", title="Polynomial degree", axis=alt.Axis(labelAngle=0)),
        y=alt.Y("abs_pct_error:Q", title="Absolute % error vs official (log scale)",
                scale=alt.Scale(type="log")))
    pts = line.mark_point(filled=True, size=80, color="#4f46e5").encode(
        tooltip=[alt.Tooltip("Degree:O"), alt.Tooltip("estimate:Q", format=",.0f"),
                 alt.Tooltip("signed_error:Q", format="+,.0f"),
                 alt.Tooltip("abs_pct_error:Q", format=".3f", title="Abs % error")])
    return _style((line + pts).properties(height=height))
