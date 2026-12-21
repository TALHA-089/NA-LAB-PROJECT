# Final verification: Project 22

Prepared 15 December 2026 for the viva on 17 December 2026. No git commit was made.

# Revision 3: 21 December 2026 (interactive application)

This section records the addition of the **Population Interpolation Studio** user interface.
It supersedes the earlier sections only where they state the test count, the page count of
the report or the file list. Revisions 2 and 1 below are kept unchanged for traceability.

## U1. Starting point

| Item | Status |
|---|---|
| GitHub `TALHA-089/NA-LAB-PROJECT`, branch `main` | latest commit `fa55fd1` ("Initial commit"); a fresh clone had a clean working tree |
| Mac repository | `.git/refs/heads/main` = `fa55fd1`, same as `origin/main` (checked from the `.git` files) |
| Tests before any change | `python -m pytest -q` -> `41 passed` (Python 3.13.18, pinned requirements) |
| Branch | all work is on `feature/streamlit-ui`, created from `fa55fd1`. **Nothing was committed or pushed** |

## U2. What was added or changed

| Area | Files |
|---|---|
| Application entry point and theme | `app.py`, `.streamlit/config.toml` |
| Eight pages | `pages/1_Dashboard.py` ... `pages/8_Reports_and_About.py` |
| UI layer (no numerical code) | `ui/paths.py`, `ui/services.py` (input checks, calls into `src/`), `ui/components.py`, `ui/charts.py` |
| Tests | `tests/test_ui_services.py` (78 tests), `tests/test_ui_app.py` (30 tests, Streamlit `AppTest`) |
| Dependencies | `requirements.txt`: `streamlit==1.68.0` and its dependencies added with exact pins; every existing pin unchanged |
| Documentation | `README.md` ("Launch the Interactive Application"), `report/report_template.md` (Section 9.1, test counts, Appendix B), `report/figures/ui_dashboard.png`, `report/figures/ui_calculator.png` (genuine screenshots), rebuilt `report/Project_Report.md` and `.pdf` |

No file in `src/`, `data/`, `results/` or the original `tests/` was modified. No numerical
algorithm was changed and no bug was found in the backend.

## U3. Verification

```
$ python -m pytest -q          # fresh virtual environment, pip install -r requirements.txt
149 passed                      # 41 original + 108 UI tests
```

* Fresh install: a new virtual environment installed `requirements.txt` without conflicts;
  `pip freeze` equals `requirements.txt` (Python 3.13.18, Linux).
* Unchanged numerical results: `python -m src.run_all` and `python -m src.report_tables` were
  rerun in a copy of the branch; all 13 CSV files in `results/` and `report/generated_tables.md`
  are byte-identical to the committed versions. (The PNG figures differ only at the byte level
  when re-rendered on another machine, as before.)
* UI values equal backend values: the tests compare every calculator output with direct calls
  to `newton_local`, `newton_forward`, `newton_backward`, `spline_estimate` and `fit_exponential`
  for all degrees 1-7 and all valid windows, and the extrapolation page with
  `results/extrapolation_results.csv` (exact match). Example: local cubic, April 1, 1985 ->
  237,041,704 persons, equal to `results/annual_estimates.csv`.
* Server launch: `python -m streamlit run app.py` started (HTTP 200, health check `ok`), and all
  eight pages were opened in Chrome and checked visually; the server log showed no errors.
* Error handling checked by tests: invalid year, degree, window and reference date; missing
  `results/` and `report/` files (pages show a notice instead of failing); regeneration needs the
  confirmation box before `src.run_all.main()` is called.
* Report: rebuilt with the new Section 9.1 and two screenshots; now 21 pages, no blank pages.

## U4. Launch

```
source .venv/bin/activate
pip install -r requirements.txt     # once, adds Streamlit
python -m streamlit run app.py      # opens http://localhost:8501 ; stop with Ctrl+C
```

# Revision 2: 21 December 2026 (final micro-revision)

This section supersedes the earlier sections where they differ. The earlier record of the
15 December revision is kept below unchanged for traceability.

## R1. Repository and Mac status (checked before editing)

| Item | Status |
|---|---|
| Public GitHub branch | `TALHA-089/NA-LAB-PROJECT`, branch `main`, one commit `24ce9f0` ("Initial commit", 2026-12-21 20:09 +05:00); 58 tracked files |
| GitHub vs the 15 Dec deliverable | all 58 files byte-identical to the files written to the Mac on 15 Dec |
| Local Mac branch and commit | `.git/HEAD` = `refs/heads/main`; `refs/heads/main` = `24ce9f0dabf733f9aea865a7af177c6b0a2d3951` = `refs/remotes/origin/main` |
| Local Mac working tree before this revision | no project file modified since the 15 Dec write (file modification times checked); the only file not on GitHub is `.DS_Store`, which `.gitignore` excludes. `git status` itself could not be run (the Mac-side shell was unavailable), so this was inferred from file times and hashes, not from git |
| Files changed in this revision | listed in R2; they are uncommitted changes on top of `24ce9f0`. Nothing was committed or pushed |
| Final PDF | `report/Project_Report.pdf` on the Mac is byte-identical to the PDF generated in this revision (checked after copying); it is **not** the same as the PDF on GitHub `main` until the team commits and pushes |

## R2. Corrections in this revision

| # | Issue | Fix | Files |
|---|---|---|---|
| 1 | Target-local coarse-grid summary weighted 1980 twice at degree 2 | kept the original summary, now labelled "Mean across valid window cases"; added a target-balanced summary (average over windows within each target year, then over target years), with counts of target years and window cases; explanation added to Section 11 | `src/experiments.py` (`coarse_grid_local_summaries`), `src/report_tables.py`, `tests/test_experiments_extra.py`, `report/report_template.md` |
| 2 | Section 16 formula rendered as "x = $ year + 0.25" | now `$t = (x - 2020)/10$` with `$x = \text{year} + 0.25$` | `report/report_template.md` |
| 3 | `official_comparison()` docstring called the official series independent | replaced with the external-but-not-fully-independent wording used in the report; algorithm unchanged | `src/experiments.py` |
| 4 | Limitation 7 split across pages 17-18 ("day gap).") | list items kept together, headings kept with the following text; "18. Limitations" and all 8 items now on page 18; still 19 pages, no blank pages | `src/build_report.py` (CSS only) |
| 5 | Test count in report | 40 -> 41 in Section 9 and Appendix B | `report/report_template.md` |

Target-local coarse-grid MAPE (interpolation targets 1960, 1980, 2000), computed from the
unrounded CSV values:

| Degree | Window cases | Mean across window cases | Target-balanced (3 years) |
|---|---|---|---|
| 1 | 3 | 0.787% | 0.787% |
| 2 | 4 | 0.864% | 0.960% |
| 3 | 3 | 0.860% | 0.860% |

They differ only at degree 2, where 1980 has two valid windows (0.094% and 1.060%). The
2020 extrapolation results (2.207%, 3.851%, 5.824%) are unchanged and identical in both
summaries.

## R3. Clean environment with the pinned versions

A new virtual environment was created and `pip install -r requirements.txt` installed
exactly the pinned versions (`pip freeze` equals `requirements.txt`):
Python 3.13.18, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1, Matplotlib 3.11.2,
openpyxl 3.1.5, pytest 9.2.0 (Linux, cloud workspace). PDF tools: pandoc 3.1.3, Chrome 158.

```
$ python -m pytest -q
.........................................                                [100%]
41 passed in 1.12s
$ python -m src.build_official_estimates   -> Wrote 76 rows (identical to the committed file)
$ python -m src.demo_table                 -> OK
$ python -m src.run_coarse_grid            -> OK
$ python -m src.run_all                    -> 13 CSV files, 5 figures
$ python -m src.report_tables              -> report/generated_tables.md
$ python -m src.build_report               -> report/Project_Report.md and .pdf (19 pages)
```

Every result CSV is byte-identical to the version on GitHub `main`; all five figures are
pixel-identical. No numerical result changed.

**Mac testing.** The team's own screenshot (21 Dec) shows `40 passed` on the Mac before
this revision. This revision adds one test; the new 41-test suite has **not** been run on
the Mac by Claude. Run `python -m pytest -q` there and expect `41 passed`.

## R4. PDF inspection

Pages 9, 10, 14, 15, 17, 18 and 19 were rendered and inspected: both coarse-grid summaries
and their explanation appear on pages 9-10; the Section 16 formula renders as math on
page 15; the limitations list is complete on page 18; references and appendices on
pages 18-19. All four required figures are present.

## R5. Status after this revision

| Item | Status |
|---|---|
| Target-balanced summary, docstring, formula, pagination | Completed and verified |
| 41 tests in a clean environment with the pinned versions | Completed and verified (cloud workspace) |
| 41 tests on the Mac | Not completed by Claude (40 passed on the Mac before this revision, per the team's screenshot) |
| Files copied to the Mac folder | Completed and verified (hash check after copying) |
| Git commit and push | Not completed (left to the team on purpose) |
| Viva preparation | No change needed: it does not quote the degree-2 summary |
| Pakistan extension (optional) | Not completed (out of scope) |

---

# Earlier record: 15 December 2026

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
