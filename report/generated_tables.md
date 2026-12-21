## Difference table

| year | population | Delta^1 y | Delta^2 y | Delta^3 y | Delta^4 y | Delta^5 y | Delta^6 y | Delta^7 y |
|---|---|---|---|---|---|---|---|---|
| 1950 | 151,325,798 | 27,997,377 | -4,108,626 | 3,553,754 | -4,168,693 | 16,501,408 | -56,488,265 | 140,834,142 |
| 1960 | 179,323,175 | 23,888,751 | -554,872 | -614,939 | 12,332,715 | -39,986,857 | 84,345,877 |  |
| 1970 | 203,211,926 | 23,333,879 | -1,169,811 | 11,717,776 | -27,654,142 | 44,359,020 |  |  |
| 1980 | 226,545,805 | 22,164,068 | 10,547,965 | -15,936,366 | 16,704,878 |  |  |  |
| 1990 | 248,709,873 | 32,712,033 | -5,388,401 | 768,512 |  |  |  |  |
| 2000 | 281,421,906 | 27,323,632 | -4,619,889 |  |  |  |  |  |
| 2010 | 308,745,538 | 22,703,743 |  |  |  |  |  |  |
| 2020 | 331,449,281 |  |  |  |  |  |  |  |

## Annual estimates (selection)

| Year (Apr 1) | Type | Local cubic Newton | Formula | Window | Degree-7 Newton |
|---|---|---|---|---|---|
| 1950 | census count | 151,325,798 | forward | 1950-1980 | 151,325,798 |
| 1955 | Newton estimate | 166,060,174 | forward | 1950-1980 | 170,101,975 |
| 1965 | Newton estimate | 191,559,019 | forward | 1950-1980 | 190,262,889 |
| 1975 | Newton estimate | 214,986,658 | forward | 1960-1990 | 215,701,985 |
| 1985 | Newton estimate | 237,041,704 | backward | 1970-2000 | 236,794,145 |
| 1995 | Newton estimate | 264,743,417 | backward | 1980-2010 | 263,859,427 |
| 2005 | Newton estimate | 295,709,240 | backward | 1990-2020 | 297,816,076 |
| 2015 | Newton estimate | 320,626,864 | backward | 1990-2020 | 314,762,338 |
| 2019 | Newton estimate | 329,364,899 | backward | 1990-2020 | 325,632,279 |
| 2020 | census count | 331,449,281 | backward | 1990-2020 | 331,449,281 |

## Coarse grid

| Held-out year | Task (vs kept range) | Formula | Degree | Target inside window | Estimate | Census count | Signed error | Abs % error |
|---|---|---|---|---|---|---|---|---|
| 1960 | interpolation | forward | 1 | yes | 177,268,862 | 179,323,175 | -2,054,313 | 1.146 |
| 1960 | interpolation | backward | 1 | no | 158,656,376 | 179,323,175 | -20,666,800 | 11.525 |
| 1960 | interpolation | forward | 2 | yes | 178,067,385 | 179,323,175 | -1,255,790 | 0.700 |
| 1960 | interpolation | backward | 2 | no | 185,914,597 | 179,323,175 | 6,591,422 | 3.676 |
| 1960 | interpolation | forward | 3 | yes | 179,375,253 | 179,323,175 | 52,078 | 0.029 |
| 1960 | interpolation | backward | 3 | yes | 179,375,253 | 179,323,175 | 52,078 | 0.029 |
| 1980 | interpolation | forward | 1 | no | 229,154,990 | 226,545,805 | 2,609,185 | 1.152 |
| 1980 | interpolation | backward | 1 | no | 218,692,040 | 226,545,805 | -7,853,764 | 3.467 |
| 1980 | interpolation | forward | 2 | yes | 226,759,422 | 226,545,805 | 213,617 | 0.094 |
| 1980 | interpolation | backward | 2 | yes | 224,143,685 | 226,545,805 | -2,402,120 | 1.060 |
| 1980 | interpolation | forward | 3 | yes | 225,451,553 | 226,545,805 | -1,094,252 | 0.483 |
| 1980 | interpolation | backward | 3 | yes | 225,451,553 | 226,545,805 | -1,094,252 | 0.483 |
| 2000 | interpolation | forward | 1 | no | 281,041,118 | 281,421,906 | -380,788 | 0.135 |
| 2000 | interpolation | backward | 1 | yes | 278,727,706 | 281,421,906 | -2,694,200 | 0.957 |
| 2000 | interpolation | forward | 2 | no | 269,063,279 | 281,421,906 | -12,358,627 | 4.391 |
| 2000 | interpolation | backward | 2 | yes | 276,910,491 | 281,421,906 | -4,511,415 | 1.603 |
| 2000 | interpolation | forward | 3 | yes | 275,602,622 | 281,421,906 | -5,819,284 | 2.068 |
| 2000 | interpolation | backward | 3 | yes | 275,602,622 | 281,421,906 | -5,819,284 | 2.068 |
| 2020 | extrapolation | forward | 1 | no | 332,927,246 | 331,449,281 | 1,477,965 | 0.446 |
| 2020 | extrapolation | backward | 1 | no | 338,763,370 | 331,449,281 | 7,314,090 | 2.207 |
| 2020 | extrapolation | forward | 2 | no | 304,978,954 | 331,449,281 | -26,470,327 | 7.986 |
| 2020 | extrapolation | backward | 2 | no | 344,215,015 | 331,449,281 | 12,765,734 | 3.851 |
| 2020 | extrapolation | forward | 3 | no | 350,754,358 | 331,449,281 | 19,305,077 | 5.824 |
| 2020 | extrapolation | backward | 3 | no | 350,754,358 | 331,449,281 | 19,305,077 | 5.824 |

## Coarse grid summary

| task | method | degree | n | MAE | MAPE_pct | max_pct_error |
|---|---|---|---|---|---|---|
| extrapolation | backward | 1 | 1 | 7,314,090 | 2.207 | 2.207 |
| extrapolation | backward | 2 | 1 | 12,765,734 | 3.851 | 3.851 |
| extrapolation | backward | 3 | 1 | 19,305,077 | 5.824 | 5.824 |
| extrapolation | forward | 1 | 1 | 1,477,965 | 0.446 | 0.446 |
| extrapolation | forward | 2 | 1 | 26,470,327 | 7.986 | 7.986 |
| extrapolation | forward | 3 | 1 | 19,305,077 | 5.824 | 5.824 |
| interpolation | backward | 1 | 3 | 10,404,922 | 5.316 | 11.525 |
| interpolation | backward | 2 | 3 | 4,501,652 | 2.113 | 3.676 |
| interpolation | backward | 3 | 3 | 2,321,871 | 0.860 | 2.068 |
| interpolation | forward | 1 | 3 | 1,681,429 | 0.811 | 1.152 |
| interpolation | forward | 2 | 3 | 4,609,345 | 1.729 | 4.391 |
| interpolation | forward | 3 | 3 | 2,321,871 | 0.860 | 2.068 |

## Coarse grid local windows

| Held-out year | Task | Degree | Window | Target inside window | Forward | Backward | Census count | Signed error | Abs % error |
|---|---|---|---|---|---|---|---|---|---|
| 1960 | interpolation | 1 | 1950-1970 | yes | 177,268,862 | 177,268,862 | 179,323,175 | -2,054,313 | 1.146 |
| 1960 | interpolation | 2 | 1950-1990 | yes | 178,067,385 | 178,067,385 | 179,323,175 | -1,255,790 | 0.700 |
| 1960 | interpolation | 3 | 1950-2010 | yes | 179,375,253 | 179,375,253 | 179,323,175 | 52,078 | 0.029 |
| 1980 | interpolation | 1 | 1970-1990 | yes | 225,960,900 | 225,960,900 | 226,545,805 | -584,906 | 0.258 |
| 1980 | interpolation | 2 | 1950-1990 | yes | 226,759,422 | 226,759,422 | 226,545,805 | 213,617 | 0.094 |
| 1980 | interpolation | 2 | 1970-2010 | yes | 224,143,685 | 224,143,685 | 226,545,805 | -2,402,120 | 1.060 |
| 1980 | interpolation | 3 | 1950-2010 | yes | 225,451,553 | 225,451,553 | 226,545,805 | -1,094,252 | 0.483 |
| 2000 | interpolation | 1 | 1990-2010 | yes | 278,727,706 | 278,727,706 | 281,421,906 | -2,694,200 | 0.957 |
| 2000 | interpolation | 2 | 1970-2010 | yes | 276,910,491 | 276,910,491 | 281,421,906 | -4,511,415 | 1.603 |
| 2000 | interpolation | 3 | 1950-2010 | yes | 275,602,622 | 275,602,622 | 281,421,906 | -5,819,284 | 2.068 |
| 2020 | extrapolation | 1 | 1990-2010 | no |  | 338,763,370 | 331,449,281 | 7,314,090 | 2.207 |
| 2020 | extrapolation | 2 | 1970-2010 | no |  | 344,215,015 | 331,449,281 | 12,765,734 | 3.851 |
| 2020 | extrapolation | 3 | 1950-2010 | no |  | 350,754,358 | 331,449,281 | 19,305,077 | 5.824 |

## Coarse grid local windows summary

| task | degree | target_years | window_cases | MAE | MAPE_pct | max_pct_error |
|---|---|---|---|---|---|---|
| extrapolation | 1 | 1 | 1 | 7,314,090 | 2.207 | 2.207 |
| extrapolation | 2 | 1 | 1 | 12,765,734 | 3.851 | 3.851 |
| extrapolation | 3 | 1 | 1 | 19,305,077 | 5.824 | 5.824 |
| interpolation | 1 | 3 | 3 | 1,777,806 | 0.787 | 1.146 |
| interpolation | 2 | 3 | 4 | 2,095,736 | 0.864 | 1.603 |
| interpolation | 3 | 3 | 3 | 2,321,871 | 0.860 | 2.068 |

## Coarse grid local windows target-balanced summary

| task | degree | target_years | window_cases | MAE | MAPE_pct | max_pct_error |
|---|---|---|---|---|---|---|
| extrapolation | 1 | 1 | 1 | 7,314,090 | 2.207 | 2.207 |
| extrapolation | 2 | 1 | 1 | 12,765,734 | 3.851 | 3.851 |
| extrapolation | 3 | 1 | 1 | 19,305,077 | 5.824 | 5.824 |
| interpolation | 1 | 3 | 3 | 1,777,806 | 0.787 | 1.146 |
| interpolation | 2 | 3 | 4 | 2,358,358 | 0.960 | 1.603 |
| interpolation | 3 | 3 | 3 | 2,321,871 | 0.860 | 2.068 |

## Coarse grid other methods

| Held-out year | Task | Method | Estimate | Abs % error |
|---|---|---|---|---|
| 1960 | interpolation | cubic spline (natural) | 178,271,123 | 0.587 |
| 1960 | interpolation | cubic spline (not-a-knot) | 179,375,253 | 0.029 |
| 1960 | interpolation | exponential | 174,424,815 | 2.732 |
| 1980 | interpolation | cubic spline (natural) | 225,349,684 | 0.528 |
| 1980 | interpolation | cubic spline (not-a-knot) | 225,451,553 | 0.483 |
| 1980 | interpolation | exponential | 220,439,273 | 2.695 |
| 2000 | interpolation | cubic spline (natural) | 277,114,229 | 1.531 |
| 2000 | interpolation | cubic spline (not-a-knot) | 275,602,622 | 2.068 |
| 2000 | interpolation | exponential | 278,592,659 | 1.005 |
| 2020 | extrapolation | cubic spline (natural) | 340,376,847 | 2.693 |
| 2020 | extrapolation | cubic spline (not-a-knot) | 350,754,358 | 5.824 |
| 2020 | extrapolation | exponential | 352,087,306 | 6.227 |

## Official comparison metrics

| Period | Method | n | Mean signed error | MAE | RMSE | MAPE % | Max abs % |
|---|---|---|---|---|---|---|---|
| 1951-2019 (all non-census years) | Newton local, degree 1 | 63 | -530,421 | 624,039 | 916,747 | 0.283 | 1.257 |
| 1951-2019 (all non-census years) | Newton local, degree 2 | 63 | -401,044 | 683,204 | 927,245 | 0.315 | 1.222 |
| 1951-2019 (all non-census years) | Newton local, degree 3 | 63 | -386,317 | 668,353 | 870,801 | 0.307 | 1.107 |
| 1951-2019 (all non-census years) | Newton local, degree 4 | 63 | -405,367 | 813,168 | 1,005,790 | 0.362 | 1.157 |
| 1951-2019 (all non-census years) | Newton local, degree 5 | 63 | -480,058 | 1,076,128 | 1,321,649 | 0.463 | 1.256 |
| 1951-2019 (all non-census years) | Newton local, degree 6 | 63 | -581,068 | 1,559,060 | 1,940,485 | 0.665 | 1.811 |
| 1951-2019 (all non-census years) | Newton local, degree 7 | 63 | -551,518 | 2,182,305 | 2,904,546 | 0.945 | 3.483 |
| 1951-2019 (all non-census years) | cubic spline (natural) | 63 | -438,038 | 754,504 | 942,543 | 0.331 | 1.130 |
| 1951-2019 (all non-census years) | cubic spline (not-a-knot) | 63 | -410,509 | 826,330 | 1,010,130 | 0.369 | 1.192 |
| 1951-2019 (all non-census years) | exponential | 63 | -2,140,461 | 4,379,770 | 4,833,149 | 1.892 | 4.024 |
| 1981-2019 (resident population only) | Newton local, degree 1 | 36 | -246,755 | 376,961 | 522,951 | 0.129 | 0.437 |
| 1981-2019 (resident population only) | Newton local, degree 2 | 36 | -153,569 | 477,412 | 600,006 | 0.177 | 0.513 |
| 1981-2019 (resident population only) | Newton local, degree 3 | 36 | -201,604 | 452,812 | 538,512 | 0.162 | 0.370 |
| 1981-2019 (resident population only) | Newton local, degree 4 | 36 | -299,077 | 690,822 | 820,700 | 0.246 | 0.502 |
| 1981-2019 (resident population only) | Newton local, degree 5 | 36 | -444,715 | 1,021,910 | 1,276,943 | 0.348 | 0.913 |
| 1981-2019 (resident population only) | Newton local, degree 6 | 36 | -819,470 | 1,604,877 | 2,038,869 | 0.545 | 1.518 |
| 1981-2019 (resident population only) | Newton local, degree 7 | 36 | -1,149,736 | 2,160,521 | 2,988,640 | 0.717 | 2.331 |
| 1981-2019 (resident population only) | cubic spline (natural) | 36 | -265,762 | 656,532 | 751,482 | 0.235 | 0.483 |
| 1981-2019 (resident population only) | cubic spline (not-a-knot) | 36 | -285,981 | 689,448 | 787,957 | 0.245 | 0.484 |
| 1981-2019 (resident population only) | exponential | 36 | -1,389,897 | 3,998,906 | 4,499,451 | 1.426 | 3.370 |

## Extrapolation

| July 1 of | t | Method | Estimate | Official (V2025) | Signed error | Abs % error | Next omitted term |
|---|---|---|---|---|---|---|---|
| 2021 | 0.125 | Newton backward deg 1 | 334,287,249 | 332,100,166 | 2,187,083 | 0.659 | -324,836 |
| 2021 | 0.125 | Newton backward deg 2 | 333,962,413 | 332,100,166 | 1,862,247 | 0.561 | 38,276 |
| 2021 | 0.125 | Newton backward deg 3 | 334,000,688 | 332,100,166 | 1,900,522 | 0.572 | 649,985 |
| 2021 | 0.125 | Newton backward deg 4 | 334,650,674 | 332,100,166 | 2,550,508 | 0.768 | 1,423,955 |
| 2021 | 0.125 | Newton backward deg 5 | 336,074,628 | 332,100,166 | 3,974,462 | 1.197 | 2,312,707 |
| 2021 | 0.125 | Newton backward deg 6 | 338,387,336 | 332,100,166 | 6,287,170 | 1.893 | 3,378,880 |
| 2021 | 0.125 | Newton backward deg 7 | 341,766,216 | 332,100,166 | 9,666,050 | 2.911 |  |
| 2021 | 0.125 | cubic spline (not-a-knot) | 334,335,210 | 332,100,166 | 2,235,044 | 0.673 |  |
| 2021 | 0.125 | cubic spline (natural) | 334,208,322 | 332,100,166 | 2,108,156 | 0.635 |  |
| 2021 | 0.125 | exponential | 348,977,704 | 332,100,166 | 16,877,538 | 5.082 |  |
| 2023 | 0.325 | Newton backward deg 1 | 338,827,997 | 336,755,052 | 2,072,945 | 0.616 | -994,720 |
| 2023 | 0.325 | Newton backward deg 2 | 337,833,278 | 336,755,052 | 1,078,226 | 0.320 | 128,239 |
| 2023 | 0.325 | Newton backward deg 3 | 337,961,517 | 336,755,052 | 1,206,465 | 0.358 | 2,317,106 |
| 2023 | 0.325 | Newton backward deg 4 | 340,278,623 | 336,755,052 | 3,523,571 | 1.046 | 5,322,316 |
| 2023 | 0.325 | Newton backward deg 5 | 345,600,939 | 336,755,052 | 8,845,887 | 2.627 | 8,981,543 |
| 2023 | 0.325 | Newton backward deg 6 | 354,582,482 | 336,755,052 | 17,827,430 | 5.294 | 13,550,568 |
| 2023 | 0.325 | Newton backward deg 7 | 368,133,050 | 336,755,052 | 31,377,998 | 9.318 |  |
| 2023 | 0.325 | cubic spline (not-a-knot) | 339,082,310 | 336,755,052 | 2,327,258 | 0.691 |  |
| 2023 | 0.325 | cubic spline (natural) | 338,641,551 | 336,755,052 | 1,886,499 | 0.560 |  |
| 2023 | 0.325 | exponential | 356,770,081 | 336,755,052 | 20,015,029 | 5.943 |  |
| 2025 | 0.525 | Newton backward deg 1 | 343,368,746 | 341,784,857 | 1,583,889 | 0.463 | -1,849,399 |
| 2025 | 0.525 | Newton backward deg 2 | 341,519,347 | 341,784,857 | -265,510 | 0.078 | 258,935 |
| 2025 | 0.525 | Newton backward deg 3 | 341,778,281 | 341,784,857 | -6,576 | 0.002 | 4,960,000 |
| 2025 | 0.525 | Newton backward deg 4 | 346,738,282 | 341,784,857 | 4,953,425 | 1.449 | 11,919,799 |
| 2025 | 0.525 | Newton backward deg 5 | 358,658,081 | 341,784,857 | 16,873,224 | 4.937 | 20,870,453 |
| 2025 | 0.525 | Newton backward deg 6 | 379,528,534 | 341,784,857 | 37,743,677 | 11.043 | 32,483,173 |
| 2025 | 0.525 | Newton backward deg 7 | 412,011,707 | 341,784,857 | 70,226,850 | 20.547 |  |
| 2025 | 0.525 | cubic spline (not-a-knot) | 344,041,328 | 341,784,857 | 2,256,471 | 0.660 |  |
| 2025 | 0.525 | cubic spline (natural) | 343,124,811 | 341,784,857 | 1,339,954 | 0.392 |  |
| 2025 | 0.525 | exponential | 364,736,455 | 341,784,857 | 22,951,598 | 6.715 |  |

## Truncation summary

| degree | mean_abs_actual_error | mean_abs_next_term | mean_remainder_heuristic |
|---|---|---|---|
| 1 | 624,039 | 415,303 | 963,601 |
| 2 | 683,204 | 307,005 | 725,585 |
| 3 | 668,353 | 278,560 | 559,612 |
| 4 | 813,168 | 403,269 | 525,389 |
| 5 | 1,076,128 | 517,734 | 620,021 |
| 6 | 1,559,060 | 764,593 | 732,757 |
| 7 | 2,182,305 |  |  |

## Exponential fit

A = 158,901,268, k = 0.011042 per year, annual growth = 1.110%, doubling time = 62.8 years
