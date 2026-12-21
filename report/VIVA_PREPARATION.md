# Viva preparation: Project 22, Estimating Population Between Census Years

Every number below comes from `results/*.csv` (run `python -m src.run_all`). Know where
each one comes from; examiners often ask "show me in the code".

## 1. Core ideas in plain words

**Interpolation.** Estimating a value *inside* the range of the data: for example 1985,
between the 1980 and 1990 censuses. The polynomial is pinned by data on both sides, so
the error stays small.

**Extrapolation.** Estimating a value *outside* the data range: 2021, 2023, 2025 are
after the last census (2020). Nothing pins the curve on the far side, and the error term
grows with every step away from the data.

**Why equal spacing is needed.** Finite differences can be calculated for both equally
and unequally spaced data. However, the standard Newton forward and backward formulas
used in this project assume equal spacing: they are written in terms of
$s = (x-x_0)/h$ with one step $h$. When observations have unequal spacing, Newton's
divided-difference method is the appropriate alternative. The US censuses are exactly
10 years apart; Pakistan's (1951, 1961, 1972, 1981, 1998, 2017, 2023) are not. Our code
rejects unequal spacing (`_prepare` in `src/newton.py`, test `test_unequal_spacing_is_rejected`).

**Forward vs backward.** Same polynomial on the same window, different starting point.
Forward starts from the first node and uses the top row of the difference table ($\Delta^k y_0$);
best near the beginning of the table. Backward starts from the last node and uses the
bottom diagonal ($\nabla^k y_n$); best near the end and for projecting past 2020. Our test
`test_forward_and_backward_agree_on_the_same_window` checks they agree to $10^{-9}$.

**Finite differences.** $\Delta y_i = y_{i+1} - y_i$, and higher differences are differences
of differences. $\Delta^k y \approx h^k f^{(k)}$, so they act like scaled derivatives. For a
degree-$m$ polynomial the $m$-th differences are constant and higher ones are zero.
In our table the higher differences *grow* (the 7th difference is 140.8 million),
which warns that a high-degree polynomial will misbehave.

**Why the degree matters.** Low degree: smooth, follows the trend, small bias. High
degree: passes through every node but oscillates between them, most strongly near the
ends (Runge-like endpoint oscillation), and outside the data it is dominated by its
huge top-order term.

**Truncation error.** Cutting the Newton series after the $\Delta^m$ term leaves out the
rest. The first omitted term, $\frac{s(s-1)\cdots(s-m)}{(m+1)!}\Delta^{m+1}y_0$, is an
error *estimate*. The exact remainder is $\frac{f^{(m+1)}(\xi)}{(m+1)!}\prod(x-x_i)$; to
turn it into a *bound* we would need a known or defensible bound on $|f^{(m+1)}|$, which
we do not have. Eight observations give differences only up to $\Delta^7$, so a degree-7
polynomial has no eighth difference and no truncation estimate from this dataset.

**Why official estimates are a useful (but not fully independent) check.** The Census
Bureau's annual population estimates provide an external demographic reference derived
from population-change information (births, deaths, migration). However, intercensal
estimates are reconciled with decennial census counts, so the comparison is not
completely statistically independent of the census observations used in our
interpolation. Comparing with the eight counts themselves would only check arithmetic.

**Spline vs global polynomial.** A cubic spline uses a separate cubic on each decade,
joined smoothly (continuous value, slope and curvature). It cannot build up the large
oscillations of a single degree-7 polynomial.

**Why exponential growth.** Population grows roughly in proportion to its size, so
$P = Ae^{kt}$ is the simplest demographic model. It assumes a constant rate, which the US
did not have (1.7%/yr in the 1950s, 0.7%/yr in the 2010s).

**Why the coarse-grid test matters.** It hides real census counts and checks whether we can
recover them, so the "true" answer is known exactly and is a real count.

## 2. Our results in one page

| Experiment | Key numbers |
|---|---|
| Coarse grid ($h=20$, degree 3) | 1960: 0.03%, 1980: 0.48%, 2000: 2.07% (interpolation); 2020: 5.82% (extrapolation, 19.3 M too high) |
| Coarse grid, fixed windows, degree 1 | forward MAPE 0.811%, backward MAPE 5.316% (backward 1960 uses 1990-2010: 11.5%) |
| Coarse grid, target-local windows | degree 1 MAPE 0.787% (worst 1.15%); degree 2: 1980 gives 0.09% or 1.06% depending on window |
| Official comparison, 1981-2019, MAPE | Newton degree 1: 0.129%, degree 3: 0.162% (MAE 452,812 persons), degree 7: 0.717%; spline 0.235-0.245%; exponential 1.426% |
| Official comparison, 1951-2019, MAPE | Newton degree 3: 0.307%, degree 7: 0.945% (1950-79 official data include Armed Forces overseas) |
| Projection, Newton backward degree 3 | 2021: +0.57%, 2023: +0.36%, 2025: -0.002% (coincidence) |
| Projection, Newton backward degree 7 | 2021: +2.9%, 2023: +9.3%, 2025: +20.5% (412.0 M vs 341.8 M) |
| Projection, spline / exponential | spline absolute errors below 0.7%; exponential 5.1-6.7% too high |
| Exponential fit | $A$ = 158.9 M at 1950, $k$ = 0.01104/yr (1.11%/yr), doubling time 62.8 years |
| Truncation | next omitted term about 0.4-0.7 times the actual error; none available for degree 7 |

## 3. Limitations to admit before they are asked

1. Only eight points: no rigorous error bound, and no truncation estimate for degree 7.
2. 1950-1979 official estimates include Armed Forces overseas; census counts do not.
3. Census is April 1, estimates are July 1: we shift by 0.25 years.
4. 2021-2025 official values are Vintage 2025 estimates and will be revised.
5. Only three projection years; 2021 had unusually slow growth (0.157% in our official series).
6. The official estimates are reconciled with the census counts, so they are not a fully independent reference.
7. The optional Pakistan extension was not done.

## 4. Likely viva questions with answers

**Q1. Why did you choose Newton's formulas and not Lagrange?**
Both give the same polynomial. Newton's form is built from the difference table, which
also shows how smooth the data are, lets us add a node by adding one term, and gives a
direct error estimate (the next term). For equally spaced data it is the natural form.

**Q2. What is $h$ and $s$ in your project?**
$h = 10$ years. $s = (x - x_0)/h$; for 1985 with $x_0 = 1950$, $s = 3.5$. For projection,
$t = (x - 2020)/10$; for July 1, 2025, $x = 2025.25$, so $t = 0.525$.

**Q3. Why do you evaluate at year + 0.25?**
Census day is April 1; official estimates are for July 1, 91 days later. $91/365.25 = 0.249$,
so 0.25 years is an approximation (off by under a day).
Comparing an April value with a July value would add roughly one quarter of a year's
growth (around 0.6 million people) of artificial error.

**Q4. When do forward and backward give different answers?**
Only when they use different nodes. On the same window they are the same polynomial. In
the coarse-grid test with degree 1, forward uses 1950-1970 and backward uses 1990-2010,
so the 1960 estimates differ (1.1% vs 11.5% error).

**Q5. Why does the degree-7 polynomial do worse than degree 3?**
It must pass through all eight points, and the data have irregular decade growth, so
its high-order coefficients are large (the 7th difference is 140.8 million). Between nodes
it oscillates (3.5% error in 1953) and beyond 2020 it shoots upward (20.5% at 2025).

**Q6. What is Runge's phenomenon, and does your project show it?**
Runge's phenomenon: interpolating a smooth function with polynomials on more and more
equally spaced nodes can make the error near the ends *grow* instead of shrink. Our
degree-7 curve shows Runge-like endpoint oscillation (3.5% too high in 1953, 2.3% too low
in 2016, Plot 2). With one fixed set of eight nodes we cannot show the growth with the
number of nodes, so we call it "Runge-like" and do not claim the full phenomenon.

**Q7. How did you compute the difference table without `numpy.diff`?**
`src/differences.py` loops: each new column entry is `prev[i+1] - prev[i]`. The test
`test_difference_table_matches_numpy_diff` uses `numpy.diff` only to check our result.

**Q8. Can you give an error bound for your estimates?**
Not a rigorous one (see also Q25). The bound needs $\max|f^{(m+1)}|$ on the interval, which we cannot know
from eight samples of real population data. We give the next-term estimate and a
derivative-form heuristic, and we measure the actual error against official data.

**Q9. Why is there no truncation estimate for degree 7?**
Eight nodes give differences only up to $\Delta^7$. The next term needs $\Delta^8$, which
needs a ninth census. We left it blank instead of inventing it.

**Q10. Which method is best?**
For interpolation, low-degree local Newton (degree 1-3) was most accurate on our data,
with the spline close behind. For short projection, low-degree Newton and the spline were
within 0.7%. But the projection test has three points, so we do not call any method
universally best.

**Q11. Degree 3 got 2025 almost exactly right. Is it a good forecaster?**
No. The same polynomial is 0.57% off at 2021. The 2025 match is a crossing of two curves
after the COVID slowdown; with three test points it is a coincidence, not skill.

**Q12. Why are all methods too high in 2021?**
Measured: official growth from July 2020 to July 2021 was 0.157%, the lowest of any year
1951-2025 in our data. The Census Bureau's Vintage 2021 release attributed the slowdown
to decreased net international migration, decreased fertility and increased mortality,
due in part to COVID-19. We did not test those causes; our point is only that past
censuses cannot anticipate a sudden change in growth.

**Q13. Why is the exponential model so poor?**
It assumes one growth rate for 70 years. The US rate fell from about 1.7% to 0.7% per year,
so the fit is too high at both ends and too low in the middle. It also does not pass
through the 2020 count, so its projection starts about 5% too high.

**Q14. Which spline boundary condition did you use and why?**
Not-a-knot (SciPy default): third derivative continuous at the second and second-last
knots, so no artificial end condition is imposed. We also report the natural spline
(zero curvature at the ends). Beyond 2020 the spline just continues its last cubic piece.

**Q15. Why does the not-a-knot spline equal Newton degree 3 in the coarse-grid test?**
With only four knots, not-a-knot forces all pieces to be one cubic, which is the unique
cubic through the four points, exactly the degree-3 Newton polynomial.

**Q16. Why is 2000 the hardest interpolation target in the coarse grid?**
The 1990s grew by 32.7 million, far above the neighbouring decades (22-27 million). A
smooth curve through 1990 and 2010 cannot know about that jump.

**Q17. Are the official estimates "true"?**
No, they are estimates too. They are built from population-change information (vital
statistics, migration), but intercensal ones are adjusted to match the censuses at the
ends of each decade. They are the best external reference available, not an
independent truth.

**Q18. What is the difference between interpolation error and extrapolation error in the formula?**
Both have $\prod (x-x_i)$. Inside the data some factors are small; outside, every factor is
at least the distance to the nearest node, so the product grows roughly like the
distance to the power $m+1$.

**Q19. What would you do with more time?**
Add Pakistan with divided differences (unequal spacing), use more censuses (1900-1940)
to get higher differences for error estimates, and test projections against future
vintages.

**Q20. How can someone reproduce your results?**
`pip install -r requirements.txt`, then `python -m pytest`, `python -m src.run_all`,
`python -m src.report_tables`, `python -m src.build_report`. All numbers in the report
come from the generated CSV files.

## 5. Additional questions after the final review

**Q21. Why does the coarse-grid test give different results depending on window placement?**
In the original fixed-window test, backward degree 1 for 1960 uses the 1990-2010 line and
extends it 30 years backwards: 11.5% error. A window that brackets 1960 (1950-1970) gives
1.15%. For 1980 with degree 2, the window 1950-1990 gives 0.09% and 1970-2010 gives 1.06%.
A Newton polynomial is only reliable near its own nodes; a target outside its window is
an extrapolation even if it is inside the overall data range. 6 of the 18 fixed-window
interpolation estimates had the target outside their window.

**Q22. Why are the official annual estimates not completely independent?**
They come from births, deaths and migration records, but intercensal estimates are
adjusted so that each decade starts and ends at the census counts. Those counts are the
same eight numbers we interpolate. So the comparison is an external check, not a fully
independent one.

**Q23. How do the equally spaced Newton formulas differ from divided differences?**
The forward/backward formulas use ordinary differences and one step $h$, with
$s = (x-x_0)/h$. Divided differences divide each difference by the distance between the
x-values, $f[x_i,x_{i+1}] = (y_{i+1}-y_i)/(x_{i+1}-x_i)$, so they work for any spacing.
On equally spaced data both give the same polynomial. Our code rejects unequal spacing
instead of silently giving a wrong answer.

**Q24. Why can a degree-7 polynomial be worse than degree 3?**
It must pass through all eight points, and our data have irregular decade growth, so
the high-order differences are large (the 7th is 140.8 million). The result oscillates:
MAPE 0.717% against 0.162% for the local cubic (1981-2019), and at July 1, 2025 the
backward degree-7 projection is 412,011,707 against the official 341,784,857 (20.5%).

**Q25. Why is a numerical error estimate not necessarily a rigorous bound?**
The first omitted term estimates the error by assuming the data behave like a polynomial
one degree higher. A bound needs $\max|f^{(m+1)}|$ on the whole interval, which eight
samples of a real population cannot give. In our results the next-term estimate was only
0.4 to 0.7 times the actual mean error, so it would have *underestimated* the error.

**Q26. Why is the almost-exact 2025 degree-3 projection not proof of forecasting ability?**
It is one point. The same polynomial is 0.57% too high in 2021 and 0.36% in 2023, and the
2025 value (341,778,281 vs 341,784,857, error 6,576) happens because the official path
recovered after the 2021 slowdown and crossed the cubic. The next omitted term at that
point is about 5.0 million, so the method itself expects errors of millions, not
thousands.

**Q27. Why does the April 1 versus July 1 adjustment matter?**
The population grew by roughly 2-3 million a year in this period, so a quarter year is
about 0.6 million people, about the same size as our interpolation MAE (452,812 for the
local cubic, 1981-2019). Comparing April values with July values would add an error as
large as the one we are measuring.
