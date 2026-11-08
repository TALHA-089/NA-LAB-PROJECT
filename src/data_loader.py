"""Load the census data files."""
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_census(path=None):
    """Return (years, population) as float arrays from the decennial census CSV."""
    path = Path(path) if path is not None else DATA_DIR / "census_decennial.csv"
    df = pd.read_csv(path)
    if list(df.columns) != ["year", "population"]:
        raise ValueError("CSV must have the columns: year, population")
    if df["population"].isna().any():
        raise ValueError("population column has blank values")
    years = df["year"].to_numpy(dtype=float)
    population = df["population"].to_numpy(dtype=float)
    steps = np.diff(years)
    if len(years) < 2 or steps[0] <= 0 or not np.all(steps == steps[0]):
        raise ValueError("years must be increasing and equally spaced")
    return years, population
