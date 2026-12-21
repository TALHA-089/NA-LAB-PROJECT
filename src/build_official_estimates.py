"""Build data/official_estimates.csv from the original Census Bureau files in data/raw/.

Run from the project root:  python -m src.build_official_estimates

Every value is copied from a Census Bureau file. Nothing is interpolated or edited here.
All values are July 1 estimates. See data/SOURCES.md for the provenance of each file.
"""
import csv
import re
from pathlib import Path

import openpyxl

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
RAW_DIR = DATA_DIR / "raw"
OUT_FILE = DATA_DIR / "official_estimates.csv"

FIELDS = ["year", "population", "reference_date", "universe", "series", "source_file"]


def _row(year, population, universe, series, source_file):
    return {
        "year": int(year),
        "population": int(population),
        "reference_date": f"{int(year)}-07-01",
        "universe": universe,
        "series": series,
        "source_file": source_file,
    }


def read_historical_1950_1989():
    """July 1, 1950-1989 from 'Historical National Population Estimates' (popclockest.txt).

    The file's note says 1940-1979 cover resident population PLUS Armed Forces overseas,
    and 1980 onward cover the resident population only. We keep that label per row.
    """
    rows = []
    pattern = re.compile(r"^\s*July 1, (\d{4})\s+([\d,]+)")
    for line in (RAW_DIR / "popclockest.txt").read_text().splitlines():
        m = pattern.match(line)
        if not m:
            continue
        year = int(m.group(1))
        if 1950 <= year <= 1989:
            universe = "resident_plus_armed_forces_overseas" if year <= 1979 else "resident"
            rows.append(_row(year, m.group(2).replace(",", ""), universe,
                             "Historical National Population Estimates (rev. 2000-06-28)",
                             "raw/popclockest.txt"))
    return rows


def read_intercensal_1990s():
    """July 1, 1990-1999 from the 1990-2000 intercensal estimates (us-est90int-07.csv)."""
    rows = []
    with open(RAW_DIR / "us-est90int-07.csv", newline="") as f:
        for rec in csv.reader(f):
            if len(rec) >= 3 and rec[1] == "All Age" and rec[0].startswith("July 1, "):
                year = int(rec[0][-4:])
                if 1990 <= year <= 1999:
                    rows.append(_row(year, rec[2], "resident",
                                     "Intercensal estimates 1990-2000 (US-EST90INT-07)",
                                     "raw/us-est90int-07.csv"))
    return rows


def read_intercensal_2000s():
    """July 1, 2000-2009 from the 2000-2010 intercensal estimates (us-est00int-tot.csv)."""
    rows = []
    with open(RAW_DIR / "us-est00int-tot.csv", newline="") as f:
        for rec in csv.DictReader(f):
            year, month = int(rec["YEAR"]), int(rec["MONTH"])
            if month == 7 and 2000 <= year <= 2009:
                rows.append(_row(year, rec["TOT_POP"], "resident",
                                 "Intercensal estimates 2000-2010 (US-EST00INT-TOT)",
                                 "raw/us-est00int-tot.csv"))
    return rows


def read_intercensal_2010s():
    """July 1, 2010-2019 from the 2010-2020 intercensal table (NST-EST2020INT-POP)."""
    ws = openpyxl.load_workbook(RAW_DIR / "nst-est2020int-pop.xlsx", read_only=True).active
    table = [r for r in ws.iter_rows(values_only=True)]
    years_row = next(r for r in table if r[2] == 2010)
    us_row = next(r for r in table if r[0] == "United States")
    rows = []
    for col, year in enumerate(years_row):
        if isinstance(year, int) and 2010 <= year <= 2019:
            rows.append(_row(year, us_row[col], "resident",
                             "Intercensal estimates 2010-2020 (NST-EST2020INT-POP)",
                             "raw/nst-est2020int-pop.xlsx"))
    return rows


def read_vintage_2025():
    """July 1, 2020-2025 from Vintage 2025 monthly national estimates (NA-EST2025-POP).

    Rows after July 1, 2025 in this file are short-term projections and are NOT used.
    """
    ws = openpyxl.load_workbook(RAW_DIR / "NA-EST2025-POP.xlsx", read_only=True).active
    rows, year = [], None
    for r in ws.iter_rows(values_only=True):
        label = r[0]
        if isinstance(label, int):
            year = label
        elif isinstance(label, str) and re.match(r"^\d{4}", label):
            year = int(label[:4])                      # e.g. "2025 [1]"
        elif label == ".July 1" and year is not None and 2020 <= year <= 2025:
            rows.append(_row(year, r[1], "resident",
                             "Vintage 2025 postcensal estimates (NA-EST2025-POP)",
                             "raw/NA-EST2025-POP.xlsx"))
    return rows


def build():
    rows = (read_historical_1950_1989() + read_intercensal_1990s() + read_intercensal_2000s()
            + read_intercensal_2010s() + read_vintage_2025())
    rows.sort(key=lambda r: r["year"])
    years = [r["year"] for r in rows]
    if years != list(range(1950, 2026)):
        raise RuntimeError(f"expected every year 1950-2025 exactly once, got {years}")
    with open(OUT_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return rows


if __name__ == "__main__":
    out = build()
    print(f"Wrote {len(out)} rows to {OUT_FILE.relative_to(OUT_FILE.parent.parent)}")
