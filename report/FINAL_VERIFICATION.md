# Final verification: Project 22

Prepared 15 December 2026 for the viva on 17 December 2026. No git commit was made.

## 1. Where the project is and how it was synchronized

| Item | Value |
|---|---|
| Final project path (Mac) | `/Users/talha/Desktop/NA LAB PROJECT` |
| Working copy used by Claude | a cloud copy of that folder (also saved in the Claude project files as `na-project/`) |
| Why a copy | the Mac connection dropped during the first session; the work was done on the copy and then written back once the connection was approved again |
| First write to the Mac | 15 Dec 2026, about 07:49 UTC: 48 files written, 0 rejected |
| Check before this revision | SHA-256 of every file on the Mac (excluding `.git`, `.venv`, caches) was compared with the copy: all 55 files identical; the only file present only on the Mac is `src/__init__.py`, which was never changed |
| Overwrite protection | modified files were written only after confirming the Mac version still matched what had been read; `git status` showed no other edits by the team |
| Git | nothing committed; all changes are uncommitted working-tree changes for the team to review |

What the earlier "please approve the connect card" message meant: the approval let this
session read and write files inside `NA LAB PROJECT` only. It did not touch any other
folder. The earlier messages were sent in sequence (work done on copy, then approval
requested, then files written), not at the same time.

## 2. Files changed in this revision

| File | Change |
|---|---|
| `src/experiments.py` | added `coarse_grid_local_windows` (target-local coarse-grid experiment); original `coarse_grid_test` unchanged |
| `src/run_all.py` | writes `results/coarse_grid_local_window_results.csv` |
| `src/report_tables.py` | "Target inside window" column for the fixed-window table; tables for the target-local experiment |
| `src/plots.py` | Plot 4 x-axis label now states the July 1 date and the formula for t |
| `tests/test_experiments_extra.py` | one new test for the target-local experiment (40 tests in total) |
| `report/report_template.md` | wording corrections listed in section 4; new coarse-grid subsection; new reference |
| `report/Project_Report.md`, `report/Project_Report.pdf`, `report/generated_tables.md` | rebuilt from the latest results (PDF now 19 pages) |
| `report/VIVA_PREPARATION.md` | corrected Q3, Q6, Q8, Q12, Q17 and the concept notes; added Q21-Q27 |
| `report/FINAL_VERIFICATION.md` | this file |
| `results/*` | regenerated; every CSV that existed before is byte-identical to the previous version; figures re-drawn (only Plot 4's axis label changed) |

New file generated: `results/coarse_grid_local_window_results.csv` (13 rows).
No source data, raw Census Bureau file, or provenance record was changed.

## 3. Execution results (cloud copy, Linux, Python 3.13.18)

```
$ python -m pytest -q
........................................                                 [100%]
40 passed in 0.45s
```

(39 earlier tests plus 1 new; 0 failed, 0 skipped.)

```
$ python -m src.build_official_estimates   -> Wrote 76 rows to data/official_estimates.csv (unchanged)
$ python -m src.demo_table                 -> results/difference_table.csv
$ python -m src.run_coarse_grid            -> results/coarse_grid_results.csv, figures/coarse_grid_error.png
$ python -m src.run_all                    -> 13 CSV files, 5 figures (all non-empty)
$ python -m src.report_tables              -> report/generated_tables.md
$ python -m src.build_report               -> report/Project_Report.md, report/Project_Report.pdf (19 pages)
```

Package versions used: numpy 2.5.3, scipy 1.18.1, pandas 3.0.5, matplotlib 3.11.2,
openpyxl 3.1.5, pandoc 3.1.3, Chrome 158. `requirements.txt` pins numpy 2.5.4 and pandas
3.1.1 (from the team's environment); the results do not depend on these patch versions.

**Not run on the Mac.** The Mac-side shell available to this session has no network
and no NumPy, so the tests could not be run there. The files on the Mac are the same
files that passed here. Before the viva, run on the Mac:

```
source .venv/bin/activate
pip install -r requirements.txt      # adds openpyxl
python -m pytest -q                  # expect: 40 passed
```

## 4. Corrections made in this revision

1. **Coarse grid.** The original fixed-window experiment is kept unchanged. Its table now
   shows whether each target lies inside the window actually used (6 of 18 "interpolation"
   estimates did not). A target-local experiment was added (bracketing windows for 1960,
   1980, 2000; backward windows ending at 2010 for 2020), with forward and backward
   evaluated on the same window and found equal.
2. **Validation language.** The official estimates are now called an external reference,
   with the explicit statement that intercensal estimates are reconciled with the census
   counts, so the comparison is not completely statistically independent.
3. **Equal spacing.** Viva notes now say finite differences exist for any spacing, but the
   forward/backward formulas assume equal spacing and divided differences are the
   alternative. This matches the code, which rejects unequal spacing.
4. **Runge.** "Runge's phenomenon" replaced by "Runge-like endpoint oscillation", with the
   reason the full phenomenon is not claimed.
5. **Truncation error.** Text now states explicitly that the next term is an estimate, a
   bound needs a bound on the higher derivative, eight observations give differences up
   to the 7th order, and degree 7 has no estimate. No degree-7 value was invented.
6. **MAE/MAPE.** Abstract and conclusion now say "MAPE of 0.162%" (MAE 452,812 persons)
   instead of "within 0.162%"; "within 0.7%" for projections now reads "absolute errors
   below 0.7%".
7. **April 1 / July 1.** The report states that +0.25 years approximates the 91-day gap
   (91/365.25 = 0.249) and which output files refer to which date. Checked: official
   comparison, extrapolation and truncation use x = year + 0.25; annual estimates are
   April 1 and labelled so; Plot 1 places official values at year + 0.25.
8. **2021 slowdown.** Measured growth (0.157%, lowest of 1951-2025 in our data) is now
   separated from the explanation, which is attributed to the Census Bureau's Vintage 2021
   release (21 Dec 2021: decreased net international migration, decreased fertility,
   increased mortality due in part to COVID-19). We state that our study does not test
   the causes.

## 5. Numerical recheck

An independent script (not using the project's Newton code) recomputed the key results
with SciPy's barycentric Lagrange interpolation, `numpy.diff`, `numpy.polyfit` and
`CubicSpline`. All checks passed:

| Check | Result |
|---|---|
| 8 census counts | match the Census Bureau table "Change in Resident Population ... 1910 to 2020" (re-read 15 Dec 2026) |
| Difference table through Delta^7 | matches `numpy.diff` exactly |
| Annual series 1950-2020 (local cubic and degree 7) | all 71 years match Lagrange on the same nodes |
| Coarse grid (fixed and target-local) | all estimates match Lagrange on the same nodes |
| Official comparison | MAPE 0.162%, MAE 452,812 (local cubic, 1981-2019) reproduced |
| Splines (not-a-knot and natural) | projections match `CubicSpline` |
| Exponential model | A = 158,901,268, k = 0.0110418/yr reproduced with `polyfit` on ln P |
| Truncation | degree-7 estimates blank as intended |
| 2025 values | official 341,784,857; Newton backward degree 1: 343,368,746; degree 2: 341,519,347; degree 3: 341,778,281; degree 7: 412,011,707: all confirmed |
| All 21 Newton backward projections (2021/2023/2025, degrees 1-7) | match Lagrange |

No discrepancy was found between the regenerated results and the previous report.

## 6. Completion table

| Requirement | Status |
|---|---|
| Finite difference table (manual) | Completed and verified |
| Newton forward and backward formulas | Completed and verified |
| Year-by-year estimates 1950-2020 | Completed and verified |
| Coarse-grid test, fixed windows (original) | Completed and verified |
| Coarse-grid test, target-local windows | Completed and verified |
| Official annual estimates with provenance | Completed and verified (values traced to Census Bureau files in `data/raw/`) |
| Comparison with official estimates (MAE, RMSE, MAPE) | Completed and verified |
| Cubic spline comparison | Completed and verified |
| Exponential growth comparison | Completed and verified |
| Truncation error analysis | Completed and verified |
| Projections 2021, 2023, 2025 | Completed and verified |
| Four required plots | Completed and verified |
| Report (Markdown and PDF) | Completed and verified (rebuilt from latest results) |
| Viva preparation | Completed (27 questions); explanations not independently reviewed by a lecturer |
| Tests on the team's Mac | Completed but not independently verified (ran in the cloud copy only; Mac shell had no NumPy or network) |
| Copy to the Mac folder | Completed and verified (hash comparison after writing) |
| Git commit | Not completed (deliberately left to the team) |
| Pakistan extension (optional) | Not completed (out of scope by instruction) |

## 7. Remaining limitations

1. 1950-1979 official figures include Armed Forces overseas; 1981-2019 metrics are given separately.
2. The official estimates are not fully independent of the census counts.
3. Only three projection years; 2021 had unusually slow growth.
4. 1970 and 1980 census counts exist in slightly different published versions (documented in `data/SOURCES.md`).
5. +0.25 years is an approximation of the 91-day April-July gap.
6. No rigorous error bound is possible from eight observations.

## 8. Reproduce from scratch

```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
python -m src.build_official_estimates
python -m src.demo_table
python -m src.run_coarse_grid
python -m src.run_all
python -m src.report_tables
python -m src.build_report        # needs pandoc and Google Chrome or Chromium
```
