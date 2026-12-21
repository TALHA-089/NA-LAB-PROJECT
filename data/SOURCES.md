# Data sources

All population figures are persons (headcounts), not thousands. Every number in
`census_decennial.csv` and `official_estimates.csv` comes from a US Census Bureau
publication. No value was interpolated, rounded or edited.

## 1. Decennial census counts (`census_decennial.csv`)
- Quantity: US resident population (50 states + DC), census day **April 1** of each census year.
- Source: US Census Bureau table "Change in Resident Population of the 50 States, the District of Columbia, and Puerto Rico: 1910 to 2020" (copy hosted at https://www.nj.gov/labor/labormarketinformation/assets/PDFs/census/2020/2020%20Apportionment/population-change-data-table.pdf).
- Cross-checks: the 2010 and 2020 counts match the Census Bureau 2020 apportionment press release (https://census.gov/newsroom/press-releases/2021/2020-census-apportionment-results.html). Decade changes for 1950, 1960, 1990, 2000 and 2010 match the State Library of Iowa table of Census Bureau data (https://www.iowadatacenter.org/datatables/UnitedStates/usstpopnumeric17902010.pdf).
- Known differences (documented, not corrected):
  - The Iowa table implies slightly different 1970 (203,302,031) and 1980 (226,542,199) counts, about 0.04% and 0.002% away from our values. These are different published versions of those two counts. We use the Census Bureau table above for all years.
  - The estimates files below start from "estimates bases" that differ slightly from the published census counts because of later Count Question Resolution and geographic corrections: April 1, 2000 base 281,424,600 (count 281,421,906); April 1, 2010 base 308,758,105 (count 308,745,538); April 1, 2020 census column in NST-EST2020INT-POP 331,449,390 and Vintage 2025 base 331,516,113 (count 331,449,281). The largest of these is 0.02%, far below the interpolation errors studied.

## 2. Official annual estimates (`official_estimates.csv`)
Built by `python -m src.build_official_estimates` from the original files kept in `data/raw/`
(downloaded from www2.census.gov on 2026-12-15). Columns: `year, population, reference_date,
universe, series, source_file`. All values are **July 1** estimates.

| Years | Series | Original file (in `data/raw/`) | Source URL | Published |
|---|---|---|---|---|
| 1950-1989 | Historical National Population Estimates: July 1, 1900 to July 1, 1999 (from Current Population Reports P-25 Nos. 311, 917, 1095) | `popclockest.txt` | https://www2.census.gov/programs-surveys/popest/tables/1900-1980/national/totals/popclockest.txt | Released 2000-04-11, revised 2000-06-28 |
| 1990-1999 | Intercensal Estimates of the US Resident Population by Age and Sex, 1990-2000 (table US-EST90INT-07), "All Age" row | `us-est90int-07.csv` | https://www2.census.gov/programs-surveys/popest/tables/1990-2000/intercensal/national/us-est90int-07.csv | Intercensal series (released after the 2000 census) |
| 2000-2009 | Monthly Intercensal Resident Population Estimates, April 1, 2000 to July 1, 2010 (US-EST00INT-TOT), MONTH = 7 | `us-est00int-tot.csv` | https://www2.census.gov/programs-surveys/popest/datasets/2000-2010/intercensal/national/us-est00int-tot.csv | Intercensal series (page revised 2021-10-08) |
| 2010-2019 | Intercensal Estimates of the Resident Population, April 1, 2010 to April 1, 2020 (NST-EST2020INT-POP), "United States" row | `nst-est2020int-pop.xlsx` | https://www2.census.gov/programs-surveys/popest/tables/2010-2020/intercensal/national/nst-est2020int-pop.xlsx | Intercensal series (page revised 2024-11-05) |
| 2020-2025 | Vintage 2025 Monthly Population Estimates for the United States, April 1, 2020 to December 1, 2026 (NA-EST2025-POP), "Resident Population", July 1 rows | `NA-EST2025-POP.xlsx` | https://www2.census.gov/programs-surveys/popest/tables/2020-2025/national/totals/NA-EST2025-POP.xlsx | Release date January 2026 (press release 2026-01-27) |

Notes and limitations:
1. **Population universe.** The note in `popclockest.txt` says the figures for 1940-1979 cover the resident population *plus Armed Forces overseas*; 1980 onward cover the resident population only. The census counts are resident population, so official figures for 1950-1979 are slightly too high for a like-for-like comparison (by the size of the overseas forces, of order 0.3-0.7%). The `universe` column marks every row, and the analysis reports metrics both for all years and for 1981-2019 only.
2. **Reference date.** Census counts are for April 1; official estimates are for July 1. The analysis evaluates every method at July 1 (x = year + 0.25, i.e. 91 days after April 1) before comparing. See `src/experiments.py` (`JULY_OFFSET`).
3. **Vintages.** 1990-2019 come from intercensal series, which are revised so that they agree with the censuses at both ends of the decade. 1950-1989 come from the Bureau's historical series compiled from Current Population Reports; the file does not say whether each decade was revised to the following census, so these years are treated as a slightly weaker reference. 2020-2025 are *postcensal* estimates from one vintage (Vintage 2025); they will be revised in future vintages and are not census counts.
4. **Projections excluded.** In NA-EST2025-POP the months after July 1, 2025 are short-term projections (file footnote [1]). They are not used.
5. **Not independent of censuses.** Intercensal estimates are themselves anchored to the census counts at decade ends, so at the census years they agree with the counts by construction. Between census years they are built from births, deaths and migration records, which is why they are a reasonable independent reference for our interpolation.

Web pages used to locate the files:
- https://www.census.gov/data/tables/time-series/demo/popest/intercensal-national.html
- https://census.gov/data/datasets/time-series/demo/popest/intercensal-2000-2010-national.html
- https://census.gov/data/tables/time-series/demo/popest/intercensal-2010-2020-national.html
- https://www.census.gov/data/datasets/time-series/demo/popest/2020s-national-total.html
