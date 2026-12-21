"""Print the finite difference table of the census counts and save it to results/.

Run from the project root:  python -m src.demo_table
"""
from pathlib import Path

import pandas as pd

from src.data_loader import load_census
from src.differences import difference_table_frame

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"


def main():
    years, population = load_census()
    df = difference_table_frame(years, population)
    df["x"] = df["x"].astype(int)
    df = df.rename(columns={"x": "year", "y": "population"})
    RESULTS_DIR.mkdir(exist_ok=True)
    df.to_csv(RESULTS_DIR / "difference_table.csv", index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.float_format", lambda v: f"{v:,.0f}")
    print(df.to_string(index=False, na_rep=""))
    print("\nSaved results/difference_table.csv")


if __name__ == "__main__":
    main()
