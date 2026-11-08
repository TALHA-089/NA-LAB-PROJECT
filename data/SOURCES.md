# Data sources

## Decennial census counts (data/census_decennial.csv)
- Quantity: US resident population (50 states + DC), April 1 of each census year.
- Source: US Census Bureau table "Change in Resident Population of the 50 States, the District of Columbia, and Puerto Rico: 1910 to 2020" (copy hosted at https://www.nj.gov/labor/labormarketinformation/assets/PDFs/census/2020/2020%20Apportionment/population-change-data-table.pdf).
- Cross-checks: the 2010 and 2020 counts match the Census Bureau 2020 apportionment press release (https://census.gov/newsroom/press-releases/2021/2020-census-apportionment-results.html). Decade changes for 1950, 1960, 1990, 2000 and 2010 match the State Library of Iowa table of Census Bureau data (https://www.iowadatacenter.org/datatables/UnitedStates/usstpopnumeric17902010.pdf).
- Known difference: the Iowa table implies slightly different 1970 (203,302,031) and 1980 (226,542,199) counts, about 0.04% and 0.002% away from the values we use. These are different published versions of those two counts. We use the values in the Census Bureau table above for all years.
- TO DO (team): re-check all 8 values on census.gov before the final report.

## Official annual estimates (data/official_estimates.csv)
- Not filled yet. To be added later from US Census Bureau population estimates (July 1 reference date).
