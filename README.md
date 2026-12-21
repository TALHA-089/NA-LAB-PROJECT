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

## Launch the Interactive Application

**Population Interpolation Studio** is a browser interface (Streamlit) to the same
numerical engine. It runs locally and needs no internet connection once the packages
are installed.

1. Open a terminal in the project folder and activate the virtual environment:

       source .venv/bin/activate          # Windows: .venv\Scripts\activate

   (First time only: `python3 -m venv .venv` and `pip install -r requirements.txt`.)

2. Start the application:

       python -m streamlit run app.py

   The browser opens at http://localhost:8501 (open that address yourself if it does not).

3. Navigate with the sidebar:
   - **Dashboard**: dataset summary, overview chart, methodology, quick links.
   - **Interpolation Calculator**: any year 1950-2025, April 1 or July 1, six methods,
     degree 1-7, forward/backward window choice; shows the estimate, formula, window,
     finite differences, classification and the official reference.
   - **Difference Table**: the full triangular table with CSV download.
   - **Method Comparison**: seven estimators for one date, errors against the official value.
   - **Extrapolation**: Newton backward projections to 2021, 2023, 2025 (degrees 1-7).
   - **Validation Results**: the saved experiment tables, and the
     **Regenerate All Experiments** button (runs `src.run_all.main()` after confirmation).
   - **Visualizations**: the report figures with PNG download.
   - **Reports & About**: project information and report/CSV downloads.

4. Stop the application with **Ctrl+C** in the terminal.

5. Run all tests (the 41 backend tests plus the UI tests):

       python -m pytest -q

The UI code is in `app.py`, `pages/` and `ui/`; it calls the functions in `src/` and never
re-implements the numerical methods. All command-line commands above work unchanged.

## Layout

- `data/` census counts, official July 1 estimates, `SOURCES.md` (provenance), `raw/` (original Census Bureau files)
- `app.py`, `pages/`, `ui/`, `.streamlit/` the interactive application (Streamlit)
- `src/` difference table, Newton formulas, spline, exponential model, error analysis, experiments, plots
- `tests/` pytest suite
- `results/` result tables (CSV) and `figures/` (the four required plots plus the coarse-grid figure)
- `report/` `Project_Report.md`/`.pdf` (built from `report_template.md`), `VIVA_PREPARATION.md`
