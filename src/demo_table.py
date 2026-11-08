"""Print the finite difference table of the census counts.

Run from the project root:  python -m src.demo_table
"""
import numpy as np
import pandas as pd

from src.data_loader import load_census
from src.differences import difference_table


def main():
    years, population = load_census()
    table = difference_table(population)
    columns = {"year": years.astype(int)}
    for k, col in enumerate(table):
        name = "population" if k == 0 else f"diff{k}"
        padded = np.full(len(years), np.nan)
        padded[: len(col)] = col
        columns[name] = padded
    pd.set_option("display.width", 250)
    pd.set_option("display.float_format", lambda v: f"{v:,.0f}")
    print(pd.DataFrame(columns).to_string(index=False))


if __name__ == "__main__":
    main()
