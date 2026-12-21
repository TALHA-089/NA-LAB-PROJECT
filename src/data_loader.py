"""Load the census data files."""
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_census(path=None):
    """Return (years, population) as float arrays from the decennial census CSV.

    Each year means the census day, April 1 of that year.
    """
    path = Path(path) if path is not None else DATA_DIR / "census_decennial.csv"
    df = pd.read_csv(path)
    if list(df.columns) != ["year", "population"]:
        raise ValueError("CSV must have the columns: year, population")
    if df["population"].isna().any():
        raise ValueError("population column has blank values")
    if df["year"].duplicated().any():
        raise ValueError("duplicate census years")
    years = df["year"].to_numpy(dtype=float)
    population = df["population"].to_numpy(dtype=float)
    steps = np.diff(years)
    if len(years) < 2 or steps[0] <= 0 or not np.all(steps == steps[0]):
        raise ValueError("years must be increasing and equally spaced")
    if np.any(population <= 0):
        raise ValueError("population values must be positive")
    return years, population


def load_official_estimates(path=None):
    """Return the Census Bureau July 1 estimates as a DataFrame sorted by year.

    Columns: year, population, reference_date, universe, series, source_file.
    """
    path = Path(path) if path is not None else DATA_DIR / "official_estimates.csv"
    df = pd.read_csv(path)
    required = {"year", "population", "reference_date", "universe", "series", "source_file"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"official estimates file is missing columns: {sorted(missing)}")
    if df.empty:
        raise ValueError("official estimates file has no rows")
    if df["population"].isna().any() or df["year"].duplicated().any():
        raise ValueError("official estimates must have one non-blank value per year")
    return df.sort_values("year").reset_index(drop=True)
