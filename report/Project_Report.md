---
title: "Estimating Population Between Census Years"
subtitle: "Numerical Analysis Lab, Project 22: Newton forward and backward difference interpolation of US census counts"
author:
  - "Talha Naveed (01-131232-089)"
  - "Arham Jan (01-131232-013)"
  - "Abdul Qayyum (01-131232-003)"
date: "December 2026"
---


# Abstract

A census counts the whole population only once every ten years. We estimate the United
States resident population between and just after the eight decennial censuses of
1950-2020 with Newton's forward and backward difference formulas, which we implement
ourselves in Python. The estimates are tested three ways: by hiding every second census
(coarse-grid test), by comparing July 1 estimates for the 63 non-census years 1951-2019
with the US Census Bureau's official annual estimates, and by comparing projections for
2021, 2023 and 2025 with the Bureau's Vintage 2025 estimates. A cubic spline and an
exponential growth model serve as comparison methods.

Low-degree local Newton polynomials work well for interpolation: against the official
estimates for 1981-2019 the local cubic has a mean absolute percentage error (MAPE) of
0.162% (mean absolute error, MAE, 452,812 persons), and degree 1 has a MAPE of 0.129%.
Raising the degree makes things worse: the single degree-7 polynomial through all eight
censuses has a MAPE of 0.717% on the same years and swings visibly between nodes. Outside the data the effect grows fast.
The backward degree-7 projection for July 1, 2025 is 412.0 million, 20.5% above the
official 341.8 million, while the absolute errors of degrees 1-3 stay below 0.7% at all
three target years. One very small error (degree 3
in 2025, 0.002%) is a coincidence of signs, not evidence of skill. We conclude that
Newton interpolation of degree 1-3 is a sound way to fill gaps between censuses, and
that polynomial extrapolation can be trusted for only a few years and only at low degree.

# 1. Introduction

Planners need population figures every year: for budgets, school places, health
services and per-capita statistics. The census gives exact counts only once a decade.
Between censuses the US Census Bureau publishes estimates built from records of births,
deaths and migration. A numerical analyst can ask a simpler question: how well can the
census counts alone, treated as samples of a smooth function, predict the population
in the years between them, and in the years after the last count?

Newton's forward and backward difference formulas are the classical tools for
equally spaced data. The US censuses of 1950-2020 are exactly ten years apart, which
makes them a clean test case. This report describes the method, the implementation,
the data and four validation experiments, and states honestly where the method fails.

# 2. Problem statement

Given the census counts $y_0, \dots, y_7$ at $x_i = 1950 + 10i$, estimate the population
$P(x)$ for every year from 1950 to 2020, and for 2021, 2023 and 2025, using Newton's
formulas; measure the error of every estimate against an external reference; and find
how far a projection past 2020 can be trusted.

# 3. Objectives

1. Implement the finite difference table and both Newton formulas without library shortcuts.
2. Produce a year-by-year population series for 1950-2020.
3. Validate it with a coarse-grid test, with the official annual estimates, and against a
   cubic spline and an exponential growth model.
4. Study the truncation error and the effect of polynomial degree.
5. Study how the projection error grows 1, 3 and 5 years beyond 2020.

# 4. Mathematical background

## 4.1 Interpolation and extrapolation

Through $n+1$ points with distinct $x_i$ there is exactly one polynomial of degree at
most $n$. Using it at a point inside $[x_0, x_n]$ is *interpolation*; using it outside is
*extrapolation*. The interpolation error is

$$f(x) - P_n(x) = \frac{f^{(n+1)}(\xi)}{(n+1)!}\prod_{i=0}^{n}(x - x_i),$$

for some $\xi$ between the smallest and largest of $x, x_0, \dots, x_n$. Inside the
interval the product $\prod (x-x_i)$ stays small because $x$ is close to some nodes.
Outside, every factor grows with the distance from the data, so the product (and the
error) grows like $|x - x_n|^{n+1}$ when $x$ is far away.

## 4.2 Finite differences

For equally spaced nodes with step $h$, the forward differences are defined recursively:

$$\Delta y_i = y_{i+1} - y_i, \qquad \Delta^{k+1} y_i = \Delta^k y_{i+1} - \Delta^k y_i .$$

The backward differences are the same numbers read from the other end of the table:
$\nabla^k y_i = \Delta^k y_{i-k}$. For a polynomial of degree $m$ the $m$-th differences
are constant and the higher ones vanish, which is why the table shows how "polynomial"
the data look. For a smooth function, $\Delta^k y \approx h^k f^{(k)}$.

# 5. Newton forward interpolation

With $s = (x - x_0)/h$,

$$P(x) = y_0 + s\,\Delta y_0 + \frac{s(s-1)}{2!}\Delta^2 y_0 + \frac{s(s-1)(s-2)}{3!}\Delta^3 y_0
+ \dots + \frac{s(s-1)\cdots(s-m+1)}{m!}\Delta^m y_0 .$$

It is anchored at the first node of the window and is the natural choice near the start
of the table, where the leading differences are available.

*Derivation sketch.* Write the shift operator $E y_i = y_{i+1} = (1+\Delta) y_i$. Then
$y(x_0 + sh) = E^s y_0 = (1+\Delta)^s y_0$, and expanding with the binomial series gives
the formula. Truncating after the $\Delta^m$ term gives the degree-$m$ polynomial through
$x_0, \dots, x_m$.

In code (`src/newton.py`, `newton_forward`) the coefficient of each term is updated from
the previous one, $c_{k+1} = c_k (s-k)/(k+1)$, so no factorials or powers are recomputed.

# 6. Newton backward interpolation

With $t = (x - x_n)/h$,

$$P(x) = y_n + t\,\nabla y_n + \frac{t(t+1)}{2!}\nabla^2 y_n + \frac{t(t+1)(t+2)}{3!}\nabla^3 y_n + \dots$$

It is anchored at the last node and uses the differences along the bottom diagonal of
the table, so it is the natural choice near the end of the data and for projection past
2020 ($t > 0$). The derivation is the same with $E^{-1} = 1 - \nabla$, giving
$y(x_n + th) = (1-\nabla)^{-t} y_n$. In code the coefficient recurrence is
$c_{k+1} = c_k (t+k)/(k+1)$ and $\nabla^k y_n$ is read as `table[k][end - k]`.

On the same window both formulas give the same polynomial; our tests check this to a
relative tolerance of $10^{-9}$ for every window and degree.

# 7. Finite difference table

The table of the eight census counts (persons; produced by `python -m src.demo_table`):

| year | population | Delta^1 y | Delta^2 y | Delta^3 y | Delta^4 y | Delta^5 y | Delta^6 y | Delta^7 y |
|---|---|---|---|---|---|---|---|---|
| 1950 | 151,325,798 | 27,997,377 | -4,108,626 | 3,553,754 | -4,168,693 | 16,501,408 | -56,488,265 | 140,834,142 |
| 1960 | 179,323,175 | 23,888,751 | -554,872 | -614,939 | 12,332,715 | -39,986,857 | 84,345,877 |  |
| 1970 | 203,211,926 | 23,333,879 | -1,169,811 | 11,717,776 | -27,654,142 | 44,359,020 |  |  |
| 1980 | 226,545,805 | 22,164,068 | 10,547,965 | -15,936,366 | 16,704,878 |  |  |  |
| 1990 | 248,709,873 | 32,712,033 | -5,388,401 | 768,512 |  |  |  |  |
| 2000 | 281,421,906 | 27,323,632 | -4,619,889 |  |  |  |  |  |
| 2010 | 308,745,538 | 22,703,743 |  |  |  |  |  |  |
| 2020 | 331,449,281 |  |  |  |  |  |  |  |

The first differences (decade growth) range from 22.2 to 32.7 million. The second
differences change sign several times and the higher differences *grow* with order
(the seventh difference is 140.8 million, almost as large as the 1950 population). For a
smooth, slowly varying function the higher differences would shrink. Here they grow
because the decade growth is irregular (the baby boom of the 1950s, the slower 1970s and
1980s, high immigration in the 1990s). This is the first warning that a high-degree
polynomial will not behave well: the $\Delta^k$ terms do not die out.

# 8. Dataset and data sources

Full provenance is in `data/SOURCES.md`; the original Census Bureau files are kept in
`data/raw/`, and `python -m src.build_official_estimates` rebuilds
`data/official_estimates.csv` from them.

**Census counts.** US resident population on April 1 of 1950, 1960, ..., 2020, from the
Census Bureau table "Change in Resident Population of the 50 States, the District of
Columbia, and Puerto Rico: 1910 to 2020". The 2010 and 2020 counts were cross-checked
against the 2020 apportionment release.

**Official annual estimates (external reference).** July 1 estimates for every year
1950-2025, taken from five Census Bureau series: the historical national estimates
(1950-1989), the intercensal estimates for 1990-2000, 2000-2010 and 2010-2020, and the
Vintage 2025 postcensal estimates (2020-2025, released January 2026). Three points
matter when comparing them with our estimates:

1. *Reference date.* Census counts are for April 1, the estimates for July 1. Every
   method is therefore evaluated at $x = \text{year} + 0.25$ before comparison. April 1
   to July 1 is 91 days, and $91/365.25 = 0.249$, so $+0.25$ years is an approximation
   that is off by under one day. Results tables say which date each value refers to:
   `annual_estimates.csv` is for April 1; `official_comparison.csv`,
   `extrapolation_results.csv` and `truncation_analysis.csv` are for July 1.
   For the projections this gives $t = 0.125, 0.325, 0.525$ for 2021, 2023, 2025.
2. *Population universe.* The 1950-1979 official figures include Armed Forces stationed
   overseas; the census counts do not. All metrics are therefore also given for
   1981-2019, where both series are resident population.
3. *Vintage.* 1990-2019 are intercensal estimates (revised to match the census at both
   ends of each decade). 2021-2025 are one consistent postcensal vintage and will be
   revised in future vintages. Months after July 2025 in that file are short-term
   projections and are not used.
4. *Independence.* The Census Bureau's annual population estimates provide an external
   demographic reference derived from population-change information. However,
   intercensal estimates are reconciled with decennial census counts, so the comparison
   is not completely statistically independent of the census observations used in our
   interpolation. It is a check of how well the counts alone reproduce the Bureau's
   year-to-year path, not a comparison with an unrelated measurement.

# 9. Implementation and software architecture

| Module | Role |
|---|---|
| `src/differences.py` | Finite difference table, built with an explicit loop (no `numpy.diff`); table as a DataFrame |
| `src/newton.py` | `newton_forward`, `newton_backward` (any window and degree), `local_window`, `newton_local` |
| `src/spline.py` | Cubic spline (SciPy `CubicSpline`), not-a-knot and natural end conditions |
| `src/exponential.py` | Exponential model $P = A e^{k(x-1950)}$ fitted by least squares on $\ln P$ |
| `src/error_analysis.py` | MAE, RMSE, MAPE; next-term truncation estimates; derivative-form heuristic |
| `src/experiments.py` | Annual estimates, coarse-grid test, official comparison, extrapolation and truncation studies |
| `src/plots.py` | The four figures, drawn only from computed results |
| `src/run_all.py` | Runs everything and writes `results/*.csv` and `results/figures/*.png` |
| `src/build_official_estimates.py` | Rebuilds the official estimates file from the raw Census Bureau files |
| `src/report_tables.py`, `src/build_report.py` | Build the tables of this report and the PDF |

NumPy and SciPy are used for array handling, for the spline, and inside the tests to
cross-check the hand-written code (`numpy.diff`, `numpy.polyfit`). The test suite
(`python -m pytest`) has 41 tests for the numerical code: exact reproduction of polynomials of degree 1, 2 and
3 by every window, forward/backward agreement for every window and degree, agreement
with `numpy.polyfit`, rejection of unequal spacing and invalid windows, the data files,
and the structure of every experiment's output. A further 108 tests cover the interactive
application of Section 9.1, giving 149 tests in total.

**Choosing the window.** For a degree-$m$ estimate at $x$, `newton_local` uses the $m+1$
consecutive censuses centred on the decade that contains $x$, shifted inwards at the ends
of the table. Points in the first half of the table use the forward formula; points in the
second half, and all projections, use the backward formula, as the proposal describes.

## 9.1 Interactive application (Population Interpolation Studio)

After the numerical project was complete, a browser-based interface was added as an
application-level enhancement; the proposal did not require a GUI. It is written with
Streamlit and runs on the user's own computer (`python -m streamlit run app.py` starts a
local server that opens in the browser), with no database, cloud service or internet
connection.

**Architecture.** `app.py` defines the navigation and theme; each of the eight pages in
`pages/` (Dashboard, Interpolation Calculator, Difference Table, Method Comparison,
Extrapolation, Validation Results, Visualizations, Reports & About) is a short script.
A thin layer `ui/services.py` validates user input and calls the existing functions
(`newton_local`, `newton_forward`, `newton_backward`, `spline_estimate`, `fit_exponential`,
`difference_table_frame`, `extrapolation_study`, `coarse_grid_local_summaries`); no
interpolation formula is re-implemented in the interface. Paths are resolved from the
project folder, so the app works from any working directory.

**Functionality.** In the calculator the user chooses a year from 1950 to 2025, the
reference date (April 1, $x = \text{year}$, or July 1, $x = \text{year} + 0.25$), one of six
methods, a degree from 1 to 7 and, for the direct forward and backward formulas, the
window. The result shows the estimate in persons, the formula, the window, $s$ or $t$, the
finite differences used as coefficients, the next omitted term, and whether the value is
an interpolation, an extrapolation (a warning is shown past April 1, 2020) or a census
date. The actual census count and the official July 1 estimate are shown separately, and
an error is computed only when the estimate is also for July 1. Other pages compare seven
estimators at one date, show the full difference table, the 2021-2025 projections, the
saved experiment tables (read from `results/`, never recomputed on viewing) and the four
figures, with CSV, PNG and report downloads. A confirmed **Regenerate All Experiments**
button runs `src.run_all.main()`.

**Testing.** 108 additional tests check that every value shown equals the backend's
output (all degrees and windows, the July 1 offset, the saved `results/` files), that
invalid years, degrees, windows and missing result files give clear messages, and,
using Streamlit's `AppTest`, that every page loads and that the calculator, warnings and
downloads work. The 41 original tests are unchanged and all 13 result tables are
byte-identical after rerunning `src.run_all`.

![Population Interpolation Studio: dashboard with the dataset summary and an interactive overview chart.](figures/ui_dashboard.png)

![Interpolation Calculator: local Newton cubic estimate for April 1, 1985, with the window, formula and the finite differences used.](figures/ui_calculator.png)

# 10. Experimental methodology

| Experiment | Training data | Reference | Output file |
|---|---|---|---|
| Year-by-year series | all 8 censuses | none (estimates) | `annual_estimates.csv` |
| Coarse-grid test (fixed and target-local windows) | 1950, 1970, 1990, 2010 ($h = 20$) | held-out censuses 1960, 1980, 2000, 2020 | `coarse_grid_results.csv`, `coarse_grid_summary.csv`, `coarse_grid_local_window_results.csv`, `coarse_grid_other_methods.csv` |
| Official comparison | all 8 censuses | July 1 official estimates, 63 non-census years 1951-2019 | `official_comparison.csv`, `official_comparison_metrics.csv` |
| Extrapolation | all 8 censuses | Vintage 2025 July 1 estimates for 2021, 2023, 2025 | `extrapolation_results.csv` |
| Truncation error | all 8 censuses | same as official comparison | `truncation_analysis.csv`, `truncation_summary.csv` |

Error measures: signed error $e = \hat P - P_{ref}$, absolute error $|e|$, absolute
percentage error $100|e|/P_{ref}$, and over a set of $n$ years
$\text{MAE} = \frac1n\sum |e_i|$, $\text{RMSE} = \sqrt{\frac1n\sum e_i^2}$,
$\text{MAPE} = \frac{100}{n}\sum |e_i|/P_{ref,i}$.

**Year-by-year series.** `results/annual_estimates.csv` has one row per year 1950-2020
(April 1). Census years keep the census count and are labelled `census count`; other
years carry the local cubic Newton estimate, labelled `Newton estimate`, with the formula,
degree and window recorded. The degree-7 estimate is given in a separate column. A
selection:

| Year (Apr 1) | Type | Local cubic Newton | Formula | Window | Degree-7 Newton |
|---|---|---|---|---|---|
| 1950 | census count | 151,325,798 | forward | 1950-1980 | 151,325,798 |
| 1955 | Newton estimate | 166,060,174 | forward | 1950-1980 | 170,101,975 |
| 1965 | Newton estimate | 191,559,019 | forward | 1950-1980 | 190,262,889 |
| 1975 | Newton estimate | 214,986,658 | forward | 1960-1990 | 215,701,985 |
| 1985 | Newton estimate | 237,041,704 | backward | 1970-2000 | 236,794,145 |
| 1995 | Newton estimate | 264,743,417 | backward | 1980-2010 | 263,859,427 |
| 2005 | Newton estimate | 295,709,240 | backward | 1990-2020 | 297,816,076 |
| 2015 | Newton estimate | 320,626,864 | backward | 1990-2020 | 314,762,338 |
| 2019 | Newton estimate | 329,364,899 | backward | 1990-2020 | 325,632,279 |
| 2020 | census count | 331,449,281 | backward | 1990-2020 | 331,449,281 |

These estimates are built from the same eight counts, so their agreement with the counts
at census years is a check of the code, not a validation. Validation follows.

![Plot 1. Census counts, the degree-7 Newton polynomial, the local cubic Newton curve and the official annual estimates.](../results/figures/population_fitted_curve.png)

# 11. Coarse-grid validation

Only every second census is kept (1950, 1970, 1990, 2010, so $h = 20$) and the four
skipped censuses are estimated. 1960, 1980 and 2000 lie inside the kept range and are
interpolation tests. 2020 lies 10 years beyond the last kept node and is an
extrapolation test. For each degree $m = 1, 2, 3$ the forward formula uses the first
$m+1$ kept nodes and the backward formula the last $m+1$, exactly as in the original
script. We call this the **fixed-window experiment** and keep it unchanged.

The "Task" column below refers to the position of the target relative to the whole kept
range (1950-2010). It does not say whether the target lies inside the particular window
of nodes that a formula used. The column "Target inside window" does: 6 of the 18
fixed-window estimates for 1960, 1980 and 2000 are made from a window that does not
contain the target, so they are really extrapolations from that window even though
the target is inside the kept range.

| Held-out year | Task (vs kept range) | Formula | Degree | Target inside window | Estimate | Census count | Signed error | Abs % error |
|---|---|---|---|---|---|---|---|---|
| 1960 | interpolation | forward | 1 | yes | 177,268,862 | 179,323,175 | -2,054,313 | 1.146 |
| 1960 | interpolation | backward | 1 | no | 158,656,376 | 179,323,175 | -20,666,800 | 11.525 |
| 1960 | interpolation | forward | 2 | yes | 178,067,385 | 179,323,175 | -1,255,790 | 0.700 |
| 1960 | interpolation | backward | 2 | no | 185,914,597 | 179,323,175 | 6,591,422 | 3.676 |
| 1960 | interpolation | forward | 3 | yes | 179,375,253 | 179,323,175 | 52,078 | 0.029 |
| 1960 | interpolation | backward | 3 | yes | 179,375,253 | 179,323,175 | 52,078 | 0.029 |
| 1980 | interpolation | forward | 1 | no | 229,154,990 | 226,545,805 | 2,609,185 | 1.152 |
| 1980 | interpolation | backward | 1 | no | 218,692,040 | 226,545,805 | -7,853,764 | 3.467 |
| 1980 | interpolation | forward | 2 | yes | 226,759,422 | 226,545,805 | 213,617 | 0.094 |
| 1980 | interpolation | backward | 2 | yes | 224,143,685 | 226,545,805 | -2,402,120 | 1.060 |
| 1980 | interpolation | forward | 3 | yes | 225,451,553 | 226,545,805 | -1,094,252 | 0.483 |
| 1980 | interpolation | backward | 3 | yes | 225,451,553 | 226,545,805 | -1,094,252 | 0.483 |
| 2000 | interpolation | forward | 1 | no | 281,041,118 | 281,421,906 | -380,788 | 0.135 |
| 2000 | interpolation | backward | 1 | yes | 278,727,706 | 281,421,906 | -2,694,200 | 0.957 |
| 2000 | interpolation | forward | 2 | no | 269,063,279 | 281,421,906 | -12,358,627 | 4.391 |
| 2000 | interpolation | backward | 2 | yes | 276,910,491 | 281,421,906 | -4,511,415 | 1.603 |
| 2000 | interpolation | forward | 3 | yes | 275,602,622 | 281,421,906 | -5,819,284 | 2.068 |
| 2000 | interpolation | backward | 3 | yes | 275,602,622 | 281,421,906 | -5,819,284 | 2.068 |
| 2020 | extrapolation | forward | 1 | no | 332,927,246 | 331,449,281 | 1,477,965 | 0.446 |
| 2020 | extrapolation | backward | 1 | no | 338,763,370 | 331,449,281 | 7,314,090 | 2.207 |
| 2020 | extrapolation | forward | 2 | no | 304,978,954 | 331,449,281 | -26,470,327 | 7.986 |
| 2020 | extrapolation | backward | 2 | no | 344,215,015 | 331,449,281 | 12,765,734 | 3.851 |
| 2020 | extrapolation | forward | 3 | no | 350,754,358 | 331,449,281 | 19,305,077 | 5.824 |
| 2020 | extrapolation | backward | 3 | no | 350,754,358 | 331,449,281 | 19,305,077 | 5.824 |

Summary by task, formula and degree (MAPE in %):

| task | method | degree | n | MAE | MAPE_pct | max_pct_error |
|---|---|---|---|---|---|---|
| extrapolation | backward | 1 | 1 | 7,314,090 | 2.207 | 2.207 |
| extrapolation | backward | 2 | 1 | 12,765,734 | 3.851 | 3.851 |
| extrapolation | backward | 3 | 1 | 19,305,077 | 5.824 | 5.824 |
| extrapolation | forward | 1 | 1 | 1,477,965 | 0.446 | 0.446 |
| extrapolation | forward | 2 | 1 | 26,470,327 | 7.986 | 7.986 |
| extrapolation | forward | 3 | 1 | 19,305,077 | 5.824 | 5.824 |
| interpolation | backward | 1 | 3 | 10,404,922 | 5.316 | 11.525 |
| interpolation | backward | 2 | 3 | 4,501,652 | 2.113 | 3.676 |
| interpolation | backward | 3 | 3 | 2,321,871 | 0.860 | 2.068 |
| interpolation | forward | 1 | 3 | 1,681,429 | 0.811 | 1.152 |
| interpolation | forward | 2 | 3 | 4,609,345 | 1.729 | 4.391 |
| interpolation | forward | 3 | 3 | 2,321,871 | 0.860 | 2.068 |

Findings:

* With degree 3 all four kept nodes are used, so forward and backward agree exactly
  (as theory says). The interpolation errors are 0.03% (1960), 0.48% (1980) and 2.07%
  (2000); the extrapolated 2020 is off by 5.82% (19.3 million too high).
* The error depends far more on *where the window is* than on the degree. The backward
  degree-1 estimate for 1960 uses the 1990-2010 line, extended 30 years backwards, and
  is 11.5% wrong. The forward degree-1 estimate for 1960 uses the 1950-1970 line and is
  1.1% wrong.
* The forward degree-1 value for 2020 (0.45%) comes from a straight line through 1950
  and 1970 extended 50 years. It is accurate by luck: US growth in persons per decade
  happened to stay near its 1950s level. It is not evidence that long linear
  extrapolation works, and the forward degree-2 value from the same start is 8.0% wrong.
* 2000 is the hardest interpolation target: the 1990s grew by 32.7 million, far above
  the trend of the neighbouring decades, and no smooth curve through 1990 and 2010 alone
  can know that.

**Target-local interpolation experiment (supplementary).** To separate the effect of
the window from the effect of the degree, each of 1960, 1980 and 2000 was estimated
again using only windows of consecutive kept nodes that *bracket* the target: two
nodes for degree 1, three for degree 2 (for 1980 two such windows exist, 1950-1990 and
1970-2010, and both are reported), and all four for degree 3. Forward and backward
formulas were applied to each window; they agree in every case (the difference column
of `results/coarse_grid_local_window_results.csv` is zero), confirming that they give the
same polynomial. **Genuine extrapolation to 2020** is reported in the same file using the
backward formula anchored at 2010 with the last 2, 3 and 4 kept nodes.

| Held-out year | Task | Degree | Window | Target inside window | Forward | Backward | Census count | Signed error | Abs % error |
|---|---|---|---|---|---|---|---|---|---|
| 1960 | interpolation | 1 | 1950-1970 | yes | 177,268,862 | 177,268,862 | 179,323,175 | -2,054,313 | 1.146 |
| 1960 | interpolation | 2 | 1950-1990 | yes | 178,067,385 | 178,067,385 | 179,323,175 | -1,255,790 | 0.700 |
| 1960 | interpolation | 3 | 1950-2010 | yes | 179,375,253 | 179,375,253 | 179,323,175 | 52,078 | 0.029 |
| 1980 | interpolation | 1 | 1970-1990 | yes | 225,960,900 | 225,960,900 | 226,545,805 | -584,906 | 0.258 |
| 1980 | interpolation | 2 | 1950-1990 | yes | 226,759,422 | 226,759,422 | 226,545,805 | 213,617 | 0.094 |
| 1980 | interpolation | 2 | 1970-2010 | yes | 224,143,685 | 224,143,685 | 226,545,805 | -2,402,120 | 1.060 |
| 1980 | interpolation | 3 | 1950-2010 | yes | 225,451,553 | 225,451,553 | 226,545,805 | -1,094,252 | 0.483 |
| 2000 | interpolation | 1 | 1990-2010 | yes | 278,727,706 | 278,727,706 | 281,421,906 | -2,694,200 | 0.957 |
| 2000 | interpolation | 2 | 1970-2010 | yes | 276,910,491 | 276,910,491 | 281,421,906 | -4,511,415 | 1.603 |
| 2000 | interpolation | 3 | 1950-2010 | yes | 275,602,622 | 275,602,622 | 281,421,906 | -5,819,284 | 2.068 |
| 2020 | extrapolation | 1 | 1990-2010 | no |  | 338,763,370 | 331,449,281 | 7,314,090 | 2.207 |
| 2020 | extrapolation | 2 | 1970-2010 | no |  | 344,215,015 | 331,449,281 | 12,765,734 | 3.851 |
| 2020 | extrapolation | 3 | 1950-2010 | no |  | 350,754,358 | 331,449,281 | 19,305,077 | 5.824 |

Two summaries are given (MAPE and maximum in %). The first is the **mean across valid
window cases**: every window counts once, so 1980 at degree 2, which has two valid
windows, contributes two of the four degree-2 cases. The second is **target-balanced**:
for each held-out year the errors are first averaged over its windows, then averaged
over the years, so 1960, 1980 and 2000 carry equal weight.

Mean across valid window cases:

| task | degree | target_years | window_cases | MAE | MAPE_pct | max_pct_error |
|---|---|---|---|---|---|---|
| extrapolation | 1 | 1 | 1 | 7,314,090 | 2.207 | 2.207 |
| extrapolation | 2 | 1 | 1 | 12,765,734 | 3.851 | 3.851 |
| extrapolation | 3 | 1 | 1 | 19,305,077 | 5.824 | 5.824 |
| interpolation | 1 | 3 | 3 | 1,777,806 | 0.787 | 1.146 |
| interpolation | 2 | 3 | 4 | 2,095,736 | 0.864 | 1.603 |
| interpolation | 3 | 3 | 3 | 2,321,871 | 0.860 | 2.068 |

Target-balanced (each held-out year has equal weight):

| task | degree | target_years | window_cases | MAE | MAPE_pct | max_pct_error |
|---|---|---|---|---|---|---|
| extrapolation | 1 | 1 | 1 | 7,314,090 | 2.207 | 2.207 |
| extrapolation | 2 | 1 | 1 | 12,765,734 | 3.851 | 3.851 |
| extrapolation | 3 | 1 | 1 | 19,305,077 | 5.824 | 5.824 |
| interpolation | 1 | 3 | 3 | 1,777,806 | 0.787 | 1.146 |
| interpolation | 2 | 3 | 4 | 2,358,358 | 0.960 | 1.603 |
| interpolation | 3 | 3 | 3 | 2,321,871 | 0.860 | 2.068 |

The two summaries differ only for degree 2. In the window-case mean, 1980 enters twice
(0.094% and 1.060%), so it has two of the four votes; because 1980 is estimated better
than 2000 (1.603%), this pulls the average down to 0.864%. In the target-balanced mean,
1980 enters once at the average of its two windows (0.577%), giving 0.960%. For
degrees 1 and 3, and for the 2020 extrapolation, each target has exactly one window, so
the two summaries are identical.

How window placement affects accuracy:

* With bracketing windows the worst degree-1 interpolation error falls from 11.5% (fixed
  backward window 1990-2010 used for 1960) to 1.15%, and the degree-1 MAPE over the three
  interpolation targets is 0.787%, against 5.316% for the fixed backward windows.
* Once the window brackets the target, degree matters less and not always in the same
  direction: for 1960 the error falls with degree (1.15%, 0.70%, 0.03%), for 2000 it rises
  (0.96%, 1.60%, 2.07%). For 1980 the two degree-2 windows give 0.09% and 1.06%: the
  choice of the third node alone changes the error tenfold.
* The 2020 errors (2.21%, 3.85%, 5.82% for degrees 1-3) are the same as the fixed
  backward results, because the fixed backward windows already end at the last kept
  node. They grow with degree, unlike the interpolation errors.

The comparison methods on the same reduced grid:

| Held-out year | Task | Method | Estimate | Abs % error |
|---|---|---|---|---|
| 1960 | interpolation | cubic spline (natural) | 178,271,123 | 0.587 |
| 1960 | interpolation | cubic spline (not-a-knot) | 179,375,253 | 0.029 |
| 1960 | interpolation | exponential | 174,424,815 | 2.732 |
| 1980 | interpolation | cubic spline (natural) | 225,349,684 | 0.528 |
| 1980 | interpolation | cubic spline (not-a-knot) | 225,451,553 | 0.483 |
| 1980 | interpolation | exponential | 220,439,273 | 2.695 |
| 2000 | interpolation | cubic spline (natural) | 277,114,229 | 1.531 |
| 2000 | interpolation | cubic spline (not-a-knot) | 275,602,622 | 2.068 |
| 2000 | interpolation | exponential | 278,592,659 | 1.005 |
| 2020 | extrapolation | cubic spline (natural) | 340,376,847 | 2.693 |
| 2020 | extrapolation | cubic spline (not-a-knot) | 350,754,358 | 5.824 |
| 2020 | extrapolation | exponential | 352,087,306 | 6.227 |

With four knots the not-a-knot spline is a single cubic, so it equals the degree-3
Newton polynomial (the identical numbers confirm both implementations). The natural
spline extrapolates 2020 better (2.69%) because its end condition forces zero curvature
at 2010, so it continues almost linearly. The exponential model is worst for 1960 and
1980 and best for 2000, again showing that one test point cannot rank the methods.

![Coarse-grid error by degree (absolute % error, log scale) for each held-out census.](../results/figures/coarse_grid_error.png)

# 12. Official annual estimate validation

For each of the 63 non-census years 1951-2019, every method built on all eight censuses
is evaluated at July 1 and compared with the official July 1 estimate:

| Period | Method | n | Mean signed error | MAE | RMSE | MAPE % | Max abs % |
|---|---|---|---|---|---|---|---|
| 1951-2019 (all non-census years) | Newton local, degree 1 | 63 | -530,421 | 624,039 | 916,747 | 0.283 | 1.257 |
| 1951-2019 (all non-census years) | Newton local, degree 2 | 63 | -401,044 | 683,204 | 927,245 | 0.315 | 1.222 |
| 1951-2019 (all non-census years) | Newton local, degree 3 | 63 | -386,317 | 668,353 | 870,801 | 0.307 | 1.107 |
| 1951-2019 (all non-census years) | Newton local, degree 4 | 63 | -405,367 | 813,168 | 1,005,790 | 0.362 | 1.157 |
| 1951-2019 (all non-census years) | Newton local, degree 5 | 63 | -480,058 | 1,076,128 | 1,321,649 | 0.463 | 1.256 |
| 1951-2019 (all non-census years) | Newton local, degree 6 | 63 | -581,068 | 1,559,060 | 1,940,485 | 0.665 | 1.811 |
| 1951-2019 (all non-census years) | Newton local, degree 7 | 63 | -551,518 | 2,182,305 | 2,904,546 | 0.945 | 3.483 |
| 1951-2019 (all non-census years) | cubic spline (natural) | 63 | -438,038 | 754,504 | 942,543 | 0.331 | 1.130 |
| 1951-2019 (all non-census years) | cubic spline (not-a-knot) | 63 | -410,509 | 826,330 | 1,010,130 | 0.369 | 1.192 |
| 1951-2019 (all non-census years) | exponential | 63 | -2,140,461 | 4,379,770 | 4,833,149 | 1.892 | 4.024 |
| 1981-2019 (resident population only) | Newton local, degree 1 | 36 | -246,755 | 376,961 | 522,951 | 0.129 | 0.437 |
| 1981-2019 (resident population only) | Newton local, degree 2 | 36 | -153,569 | 477,412 | 600,006 | 0.177 | 0.513 |
| 1981-2019 (resident population only) | Newton local, degree 3 | 36 | -201,604 | 452,812 | 538,512 | 0.162 | 0.370 |
| 1981-2019 (resident population only) | Newton local, degree 4 | 36 | -299,077 | 690,822 | 820,700 | 0.246 | 0.502 |
| 1981-2019 (resident population only) | Newton local, degree 5 | 36 | -444,715 | 1,021,910 | 1,276,943 | 0.348 | 0.913 |
| 1981-2019 (resident population only) | Newton local, degree 6 | 36 | -819,470 | 1,604,877 | 2,038,869 | 0.545 | 1.518 |
| 1981-2019 (resident population only) | Newton local, degree 7 | 36 | -1,149,736 | 2,160,521 | 2,988,640 | 0.717 | 2.331 |
| 1981-2019 (resident population only) | cubic spline (natural) | 36 | -265,762 | 656,532 | 751,482 | 0.235 | 0.483 |
| 1981-2019 (resident population only) | cubic spline (not-a-knot) | 36 | -285,981 | 689,448 | 787,957 | 0.245 | 0.484 |
| 1981-2019 (resident population only) | exponential | 36 | -1,389,897 | 3,998,906 | 4,499,451 | 1.426 | 3.370 |

![Plot 2. Signed error of July 1 estimates against the official series. Shaded years: official series includes Armed Forces overseas.](../results/figures/error_vs_year.png)

Findings:

* Low-degree local Newton polynomials track the official series closely. Over
  1981-2019 (same population definition), degree 1 has MAPE 0.129%, degree 3 0.162%;
  the largest single error for degree 3 is 0.370%.
* The error rises steadily from degree 3 to degree 7 (MAPE 0.162% to 0.717% over
  1981-2019). The degree-7 polynomial through all censuses oscillates: it is 3.5% too
  high in 1953 and 2.3% too low in 2016 (Plot 2). We describe this as **Runge-like
  endpoint oscillation**: the largest swings are in the first and last decades, as in
  Runge's classical example. With one fixed set of eight nodes we cannot show the
  defining feature of Runge's phenomenon (error that grows as more equally spaced
  nodes are added), so we do not claim it.
* The errors in 1950-1979 are larger for every method, and the mean signed error is
  negative. Part of this is the definitional difference (the official figures there
  include Armed Forces overseas); part is real curvature of the baby-boom decades that
  the census counts alone cannot reveal. We cannot separate the two with these data,
  so we do not claim a cleaner accuracy figure for those years.
* All methods have a negative mean signed error: they tend to fall below the official
  series in the middle of decades. Intercensal estimates are adjusted so that each
  decade starts and ends at the census counts, so part of this pattern may reflect how
  the reference itself was built; we did not test this.
* Agreement with the official series is not "truth": the official figures are estimates
  too. They are built from population-change information (births, deaths and
  migration), which is why they are a useful external reference. But intercensal
  estimates are reconciled with the decennial counts, so the comparison is not
  completely statistically independent of the eight observations we interpolate.

# 13. Cubic spline comparison

`src/spline.py` uses SciPy's `CubicSpline` through the eight census counts. The default
end condition is **not-a-knot** (the third derivative is continuous at the second and
the second-to-last knots); the **natural** end condition (zero second derivative at 1950
and 2020) is reported too. Extrapolation is enabled: beyond 2020 the spline simply
continues the cubic piece of the last interval, which is a convenience, not a model of
population growth.

For interpolation the spline is close to the local Newton cubic but slightly worse on
these data (1981-2019 MAPE 0.245% not-a-knot, 0.235% natural, against 0.162% for local
Newton degree 3 and 0.129% for degree 1). The spline is much better than the single
degree-7 polynomial (0.717%) because it is piecewise cubic and cannot oscillate the
same way. Beyond 2020 both spline variants have absolute errors below 0.7% for all three target years
(table in Section 16).

# 14. Exponential growth comparison

`src/exponential.py` fits $P(x) = A\,e^{k(x-1950)}$ by ordinary least squares on
$\ln P$ (a straight line in $x$, solved with the normal equations). Fitted to all eight
censuses:

A = 158,901,268, k = 0.011042 per year, annual growth = 1.110%, doubling time = 62.8 years

The model assumes one constant growth rate for 70 years and does **not** pass through
the census points. US growth fell from about 1.7% per year in the 1950s to about 0.7% in
the 2010s, so the single exponential is too high at both ends and too low in the middle
(Plot 2). Its interpolation MAPE is 1.426% (1981-2019), roughly ten times worse than
local Newton. For projection it starts from the fitted curve, not from the 2020 count,
so it is already about 5% too high at 2021 (Section 16). A model fitted only to recent
censuses would do better, but it would no longer be the model proposed.

# 15. Truncation error analysis

## 15.1 The omitted term

The degree-$m$ Newton polynomial is the series of Section 5 cut after the $\Delta^m$
term. If the data came from a polynomial of degree $m+1$, the error would be exactly
the next term:

$$T_{m+1}^{\text{fwd}}(x) = \frac{s(s-1)\cdots(s-m)}{(m+1)!}\,\Delta^{m+1} y_0, \qquad
T_{m+1}^{\text{bwd}}(x) = \frac{t(t+1)\cdots(t+m)}{(m+1)!}\,\nabla^{m+1} y_n .$$

For real data the next term is only an *estimate* of the error. It equals
$P_{m+1}(x) - P_m(x)$, the change from adding one more node, which our tests confirm
numerically.

## 15.2 The derivative form

The exact remainder is
$R_m(x) = \dfrac{f^{(m+1)}(\xi)}{(m+1)!}\prod_{i}(x-x_i)$. Since
$\Delta^{m+1} y \approx h^{m+1} f^{(m+1)}$, replacing $f^{(m+1)}(\xi)$ by
$\Delta^{m+1}y/h^{m+1}$ turns the remainder into the next term above, which is why the
two forms agree. A **rigorous** bound needs $\max |f^{(m+1)}|$ over the whole interval.
Eight samples of a real population cannot give that: the population is not a known
smooth function, and the finite differences only sample its derivatives at a few
points. `remainder_heuristic` uses the largest $|\Delta^{m+1} y|/h^{m+1}$ in the table as a
stand-in; it is an order-of-magnitude estimate, not a bound.

## 15.3 Degree 7

With eight nodes the table ends at $\Delta^7$. A degree-7 interpolant has no $\Delta^8$
term to estimate its error, so **no truncation estimate is reported for degree 7**. To
obtain one we would need a ninth census (for example 1940 or 2030), or an assumed bound
on $|f^{(8)}|$ from outside knowledge. We do not invent either.

## 15.4 Results

Mean over the 63 non-census years of the actual absolute error (against the official
estimate) and of the two estimates:

| degree | mean_abs_actual_error | mean_abs_next_term | mean_remainder_heuristic |
|---|---|---|---|
| 1 | 624,039 | 415,303 | 963,601 |
| 2 | 683,204 | 307,005 | 725,585 |
| 3 | 668,353 | 278,560 | 559,612 |
| 4 | 813,168 | 403,269 | 525,389 |
| 5 | 1,076,128 | 517,734 | 620,021 |
| 6 | 1,559,060 | 764,593 | 732,757 |
| 7 | 2,182,305 |  |  |

These are error *estimates*, not error *bounds*: the first omitted term estimates the
error, and the derivative form would give a bound only with a defensible bound on
$|f^{(m+1)}|$, which we do not have. The next-term estimate has the right order of magnitude but is only about 0.4 to 0.7
times the actual error for every degree. The reason is that the actual error
contains components the next term cannot see: the omitted terms beyond $m+1$ (which do
not shrink here, see Section 7), and the irregular year-to-year changes of a real
population between censuses. The derivative-form heuristic, which uses the largest
difference in the table, is of the same size as the actual error (above it for degree 1,
below it for degrees 3-6), so it does not work as a guaranteed bound either. Neither estimate suggests that
raising the degree helps: the next term grows from degree 3 to degree 6, as the actual
error does.

# 16. Extrapolation beyond 2020

The backward formula anchored at 2020 projects July 1 of 2021, 2023 and 2025
($t = (x - 2020)/10$ with $x = \text{year} + 0.25$) for degrees 1 to 7. Every result is kept
as computed:

| July 1 of | t | Method | Estimate | Official (V2025) | Signed error | Abs % error | Next omitted term |
|---|---|---|---|---|---|---|---|
| 2021 | 0.125 | Newton backward deg 1 | 334,287,249 | 332,100,166 | 2,187,083 | 0.659 | -324,836 |
| 2021 | 0.125 | Newton backward deg 2 | 333,962,413 | 332,100,166 | 1,862,247 | 0.561 | 38,276 |
| 2021 | 0.125 | Newton backward deg 3 | 334,000,688 | 332,100,166 | 1,900,522 | 0.572 | 649,985 |
| 2021 | 0.125 | Newton backward deg 4 | 334,650,674 | 332,100,166 | 2,550,508 | 0.768 | 1,423,955 |
| 2021 | 0.125 | Newton backward deg 5 | 336,074,628 | 332,100,166 | 3,974,462 | 1.197 | 2,312,707 |
| 2021 | 0.125 | Newton backward deg 6 | 338,387,336 | 332,100,166 | 6,287,170 | 1.893 | 3,378,880 |
| 2021 | 0.125 | Newton backward deg 7 | 341,766,216 | 332,100,166 | 9,666,050 | 2.911 |  |
| 2021 | 0.125 | cubic spline (not-a-knot) | 334,335,210 | 332,100,166 | 2,235,044 | 0.673 |  |
| 2021 | 0.125 | cubic spline (natural) | 334,208,322 | 332,100,166 | 2,108,156 | 0.635 |  |
| 2021 | 0.125 | exponential | 348,977,704 | 332,100,166 | 16,877,538 | 5.082 |  |
| 2023 | 0.325 | Newton backward deg 1 | 338,827,997 | 336,755,052 | 2,072,945 | 0.616 | -994,720 |
| 2023 | 0.325 | Newton backward deg 2 | 337,833,278 | 336,755,052 | 1,078,226 | 0.320 | 128,239 |
| 2023 | 0.325 | Newton backward deg 3 | 337,961,517 | 336,755,052 | 1,206,465 | 0.358 | 2,317,106 |
| 2023 | 0.325 | Newton backward deg 4 | 340,278,623 | 336,755,052 | 3,523,571 | 1.046 | 5,322,316 |
| 2023 | 0.325 | Newton backward deg 5 | 345,600,939 | 336,755,052 | 8,845,887 | 2.627 | 8,981,543 |
| 2023 | 0.325 | Newton backward deg 6 | 354,582,482 | 336,755,052 | 17,827,430 | 5.294 | 13,550,568 |
| 2023 | 0.325 | Newton backward deg 7 | 368,133,050 | 336,755,052 | 31,377,998 | 9.318 |  |
| 2023 | 0.325 | cubic spline (not-a-knot) | 339,082,310 | 336,755,052 | 2,327,258 | 0.691 |  |
| 2023 | 0.325 | cubic spline (natural) | 338,641,551 | 336,755,052 | 1,886,499 | 0.560 |  |
| 2023 | 0.325 | exponential | 356,770,081 | 336,755,052 | 20,015,029 | 5.943 |  |
| 2025 | 0.525 | Newton backward deg 1 | 343,368,746 | 341,784,857 | 1,583,889 | 0.463 | -1,849,399 |
| 2025 | 0.525 | Newton backward deg 2 | 341,519,347 | 341,784,857 | -265,510 | 0.078 | 258,935 |
| 2025 | 0.525 | Newton backward deg 3 | 341,778,281 | 341,784,857 | -6,576 | 0.002 | 4,960,000 |
| 2025 | 0.525 | Newton backward deg 4 | 346,738,282 | 341,784,857 | 4,953,425 | 1.449 | 11,919,799 |
| 2025 | 0.525 | Newton backward deg 5 | 358,658,081 | 341,784,857 | 16,873,224 | 4.937 | 20,870,453 |
| 2025 | 0.525 | Newton backward deg 6 | 379,528,534 | 341,784,857 | 37,743,677 | 11.043 | 32,483,173 |
| 2025 | 0.525 | Newton backward deg 7 | 412,011,707 | 341,784,857 | 70,226,850 | 20.547 |  |
| 2025 | 0.525 | cubic spline (not-a-knot) | 344,041,328 | 341,784,857 | 2,256,471 | 0.660 |  |
| 2025 | 0.525 | cubic spline (natural) | 343,124,811 | 341,784,857 | 1,339,954 | 0.392 |  |
| 2025 | 0.525 | exponential | 364,736,455 | 341,784,857 | 22,951,598 | 6.715 |  |

![Plot 4. Absolute % error of each July 1 projection (log scale) against the target year minus 2020. Measured from the April 1, 2020 census the distances are 1.25, 3.25 and 5.25 years.](../results/figures/error_vs_distance.png)

Findings:

* **Degree matters more than anything else.** The absolute errors of degrees 1-3 are at most 0.66% at all three
  dates. From degree 4 upwards the error grows with degree and with distance: degree 7
  is 2.9% too high at 2021, 9.3% at 2023 and 20.5% at 2025 (412.0 million against 341.8
  million). Degree 6 reaches 11.0% at 2025.
* **Why.** The backward series for degree $m$ multiplies $\nabla^m y_n$ by
  $t(t+1)\cdots(t+m-1)/m!$. Inside the data ($-1 < t < 0$) some factors are small
  and of alternating sign; beyond the data all factors are positive and growing, and
  the large high-order differences of Section 7 (e.g. $\nabla^7 y_n = 140.8$ million)
  enter with full weight. The polynomial follows its own highest-order term, not the
  population.
* **The best number is a coincidence.** Degree 3 at 2025 is off by only 6,576 persons
  (0.002%). At 2021 the same polynomial is 0.57% too high. The 2025 match happens
  because population growth recovered after 2021 and the cubic's curve crossed the
  official path; it would be wrong to say the cubic "predicts" 2025 to 0.002%.
* **2021 is hard for every method.** All methods are 0.56% or more too high at 2021.
  *Measured:* in the official series, growth from July 2020 to July 2021 was 0.157%, the
  lowest of any year from 1951 to 2025 in `data/official_estimates.csv`. *Interpretation,
  from the Census Bureau:* its Vintage 2021 release (21 December 2021) reported 0.1%
  growth, the lowest since the nation's founding, and attributed it to decreased net
  international migration, decreased fertility, and increased mortality due in part to
  the COVID-19 pandemic. Our study does not test these causes; it only shows that an
  interpolant of past censuses cannot anticipate a sudden change in growth.
* **Spline and exponential.** The splines have absolute errors below 0.7% at all three dates because
  they continue a nearly straight end piece. The exponential model is 5.1-6.7% too high
  because it starts from its own fitted curve, not from the 2020 count, and assumes the
  long-run growth rate of 1.11% per year, well above the recent rate.
* **Next term as a warning sign.** For degrees 4-6 the next omitted term is of the same
  size as the actual error (e.g. degree 6 at 2025: next term 32.5 million, actual error
  37.7 million). A large next term is a cheap and useful warning that a projection
  should not be trusted.

![Plot 3. Error against polynomial degree: coarse-grid test (left), interpolation against official estimates (centre), extrapolation past 2020 (right, log scale).](../results/figures/error_vs_degree.png)

# 17. Results and comparative discussion

| Task | Best supported by our results | Evidence | Caution |
|---|---|---|---|
| Interpolation between censuses | Local Newton, degree 1-3 | MAPE 0.129-0.177% vs official, 1981-2019 | Errors up to about 1.1% in the 1960s |
| Interpolation, global polynomial | Not recommended | Degree 7 MAPE 0.717%, oscillates near the ends | |
| Interpolation, smooth curve | Cubic spline is a sound alternative | MAPE 0.235-0.245% | Slightly worse than local Newton here |
| Interpolation, exponential | Not suitable over 70 years | MAPE 1.426% | Constant-rate assumption fails |
| Short projection (1-5 years) | Newton backward degree 1-3 or spline | All absolute errors below 0.7% | Three test points only; unusually slow growth in 2021 |
| Projection with high degree | Fails | Degree 7: 20.5% at 5 years | Grows with distance and degree |

No method is "best" in general: the ranking changes between the coarse-grid test, the
annual comparison and the projections, and the projection study has only three target
years. What the results do show consistently is (1) low degree beats high degree, (2)
error grows quickly outside the data, and (3) the window position matters as much as the
degree.

# 18. Limitations

1. Eight data points: one cannot estimate a rigorous error bound, and the degree-7
   polynomial has no truncation estimate.
2. The 1950-1979 official estimates include Armed Forces overseas, so their comparison
   is not like-for-like; metrics for 1981-2019 are given separately.
3. The official estimates are an external but not fully independent reference: the
   intercensal series are reconciled with the same decennial counts we interpolate.
4. The official estimates are themselves estimates; the 2021-2025 values are one
   postcensal vintage and will be revised.
5. The extrapolation study has three target years, all affected by the post-2020 shock.
6. The census counts of 1970 and 1980 exist in slightly different published versions
   (differences of 0.04% and 0.002%, see `data/SOURCES.md`).
7. The April 1 to July 1 shift (0.25 years) is applied in the time variable, which
   assumes the interpolating curve is valid within the year; this is consistent with
   the method but is an assumption (0.25 years approximates the 91-day gap).
8. The Pakistan extension with divided differences, listed in the proposal as optional
   ("if time allows"), was not done.

# 19. Conclusion

Newton's forward and backward formulas, implemented from the finite difference table,
reproduce polynomials exactly and give reliable population estimates between US
censuses when used with low degree on the nearest censuses: a MAPE of 0.129-0.177%
against the Census Bureau's annual estimates for 1981-2019 (an external reference, though
not fully independent of the census counts). Using all eight
censuses in one degree-7 polynomial makes interpolation worse and extrapolation
dangerous: five years past 2020 it is 20.5% wrong, while low-degree backward projections
have absolute errors below 0.7%. The coarse-grid test tells the same story at a larger
spacing, and its target-local version shows that the choice of window matters as much
as the degree.
Extrapolation therefore fails for the reasons the theory predicts: the remainder term
grows with the distance from the data and with the size of the high-order differences,
and the population can change in ways that no interpolant of past counts can know
(the Census Bureau links the 2020-2021 slowdown to lower immigration and fertility and
to higher mortality, partly due to COVID-19).

# 20. References

1. U.S. Census Bureau. Change in Resident Population of the 50 States, the District of
   Columbia, and Puerto Rico: 1910 to 2020. (Copy: New Jersey Department of Labor.)
2. U.S. Census Bureau (2021). 2020 Census Apportionment Results, press release.
3. U.S. Census Bureau (2000). Historical National Population Estimates: July 1, 1900 to
   July 1, 1999 (popclockest.txt).
4. U.S. Census Bureau. Intercensal Estimates of the United States Resident Population
   by Age and Sex, 1990-2000 (US-EST90INT-07).
5. U.S. Census Bureau. Monthly Intercensal Resident Population Estimates, 2000-2010
   (US-EST00INT-TOT).
6. U.S. Census Bureau (2024). Intercensal Estimates of the Resident Population,
   2010-2020 (NST-EST2020INT-POP).
7. U.S. Census Bureau (2026). Monthly Population Estimates for the United States:
   April 1, 2020 to December 1, 2026 (NA-EST2025-POP), Vintage 2025.
8. Burden, R. L., & Faires, J. D. *Numerical Analysis*. Brooks/Cole (interpolation,
   Newton's difference formulas, error term).
9. U.S. Census Bureau (2021). "U.S. Population Grew by 0.1%, Lowest Rate Since the
   Nation's Founding," press release, 21 December 2021,
   https://www.census.gov/newsroom/press-releases/2021/2021-population-estimates.html
10. Virtanen, P. et al. (2020). SciPy 1.0: Fundamental Algorithms for Scientific
   Computing in Python. *Nature Methods* 17, 261-272.

Full URLs for references 1-7 are listed in `data/SOURCES.md`.

# Appendix A: Key code

Newton forward formula (`src/newton.py`):

```python
s = (np.asarray(x, dtype=float) - x_nodes[start]) / h
result = 0.0
term = 1.0
for k in range(degree + 1):
    result = result + term * table[k][start]      # table[k][start] = D^k y_start
    term = term * (s - k) / (k + 1)
```

Newton backward formula:

```python
t = (np.asarray(x, dtype=float) - x_nodes[end]) / h
for k in range(degree + 1):
    result = result + term * table[k][end - k]    # table[k][end-k] = N^k y_end
    term = term * (t + k) / (k + 1)
```

Difference table (`src/differences.py`):

```python
while len(table[-1]) > 1:
    prev = table[-1]
    nxt = np.empty(len(prev) - 1)
    for i in range(len(prev) - 1):
        nxt[i] = prev[i + 1] - prev[i]
    table.append(nxt)
```

# Appendix B: Reproducing every result

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q                      # 149 tests (41 numerical + 108 UI)
python -m src.build_official_estimates   # data/official_estimates.csv from data/raw/
python -m src.demo_table                 # difference table
python -m src.run_coarse_grid            # coarse-grid table and figure
python -m src.run_all                    # all result tables and the four plots
python -m src.report_tables              # tables for this report
python -m src.build_report               # Project_Report.md and Project_Report.pdf
python -m streamlit run app.py           # optional: the interactive application
```

The PDF step needs `pandoc` and Google Chrome (or Chromium); everything else needs only
the Python packages in `requirements.txt`. All result files are listed in Section 10.
