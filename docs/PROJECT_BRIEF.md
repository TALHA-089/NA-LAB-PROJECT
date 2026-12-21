# Project brief (read this first in every session)

Project: Numerical Analysis lab, Project 22 - Population between census years.
Goal: estimate US population in non-census years with Newton forward and backward interpolation, project one year past 2020, and measure how far extrapolation can be trusted.
Data: US decennial census counts 1950-2020 (8 points, spacing h = 10 years) from the US Census Bureau, plus the Bureau's official annual estimates for validation. Use ONE population definition for all years.

Rules:
- We implement the difference table and the Newton forward/backward formulas ourselves. NumPy/SciPy are used only to cross-check results.
- Every function gets a pytest test. Tests must pass before committing.
- Never invent or guess data. Missing numbers stay blank until we fill them from census.gov.
- Validation: coarse-grid test (table from 1950, 1970, 1990, 2010; estimate 1960, 1980, 2000, 2020), comparison with official estimates, comparison with cubic spline and an exponential model, error vs polynomial degree, error vs distance beyond 2020.
- The report needs: method, derivation, results table, plots, error discussion, conclusion.

Deadlines: proposal Nov 10, 2026. Final evaluation and viva Dec 17, 2026 (moved from Dec 15).

