# Estimating Population Between Census Years
Numerical Analysis lab project 22 (Newton forward/backward interpolation of US census counts).
Team: Talha Naveed, Arham Jan, Abdul Qayyum.

## Setup

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python -m pytest -q

## Reproduce every result

    python -m src.build_official_estimates   # data/official_estimates.csv from data/raw/ (Census Bureau files)
    python -m src.demo_table                 # finite difference table -> results/difference_table.csv
    python -m src.run_coarse_grid            # coarse-grid test -> results/coarse_grid_results.csv + figure
    python -m src.run_all                    # all experiments -> results/*.csv, results/figures/*.png
    python -m src.report_tables              # report tables -> report/generated_tables.md
    python -m src.build_report               # report/Project_Report.md and .pdf (PDF needs pandoc + Chrome)

## Layout

- `data/` census counts, official July 1 estimates, `SOURCES.md` (provenance), `raw/` (original Census Bureau files)
- `src/` difference table, Newton formulas, spline, exponential model, error analysis, experiments, plots
- `tests/` pytest suite
- `results/` result tables (CSV) and `figures/` (the four required plots plus the coarse-grid figure)
- `report/` `Project_Report.md`/`.pdf` (built from `report_template.md`), `VIVA_PREPARATION.md`
