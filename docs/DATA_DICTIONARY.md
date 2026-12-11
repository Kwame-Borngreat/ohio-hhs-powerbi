# Data Dictionary & Sources

> ⚠️ **All record-level data in this repository is SYNTHETIC**, produced by
> `scripts/generate_data.py`. County-level values are *modelled*, not actual.
> Statewide **magnitudes and trends are calibrated** to publicly reported Ohio
> figures (cited below) so the dashboard behaves like real HHS data. Do not use
> these numbers for research, policy, or reporting.

## Tables

### `dim_date` (84 rows — monthly, 2018-01 … 2024-12)
| Column | Type | Notes |
|--------|------|-------|
| DateKey | int | `yyyymmdd` of month start; primary key |
| FullDate | date | First of month |
| Year, QuarterNum, QuarterName, MonthNum, MonthName, MonthShort, MonthYear | — | Calendar attributes |

### `dim_year` (7 rows)
| Column | Type | Notes |
|--------|------|-------|
| Year | int | 2018–2024; PK |
| YearLabel | text | e.g. “CY 2024” |

### `dim_county` (88 rows — all Ohio counties)
| Column | Type | Notes |
|--------|------|-------|
| CountyID | int | PK |
| CountyName | text | |
| FIPS | int | Synthetic FIPS-style code |
| Region | text | NORTHEAST / NORTHWEST / CENTRAL / SOUTHEAST / SOUTHWEST |
| AppalachianFlag | char | `Y` for Ohio's 32 Appalachian counties |
| UrbanRuralClass | text | Urban / Suburban-Mid / Rural by population band |
| PopulationApprox | int | Approximate 2020 population, for scaling only |

### `dim_program` (4 rows)
Medicaid · SNAP · TANF (OWF) · WIC, each with a `ProgramCategory`.

### `dim_race` (4 rows)
White non-Hispanic · Black non-Hispanic · Hispanic · Other/Multiple.

### `fact_enrollment` (29,568 rows — county × month × program)
| Column | Notes |
|--------|-------|
| DateKey, CountyID, ProgramID | Composite key / foreign keys |
| Enrollees | Avg enrollees that month |

### `fact_overdose` (616 rows — county × year)
| Column | Notes |
|--------|-------|
| Year, CountyID | Composite key |
| Deaths | Unintentional drug overdose deaths |
| FentanylInvolvedDeaths | Subset involving synthetic opioids |
| RateSuppressedFlag | `Y` when Deaths < 10 (ODH suppression rule) |

### `fact_births` (2,464 rows — county × year × race)
| Column | Notes |
|--------|-------|
| Year, CountyID, RaceID | Composite key |
| LiveBirths, InfantDeaths, PretermBirths | Counts |

## Calibration anchors (real, public)

| Indicator | Real figure used | Source |
|-----------|------------------|--------|
| Overdose deaths 2022 / 2023 | 4,915 / 4,452 | Ohio Dept. of Health, *2023 Unintentional Drug Overdose Annual Report* |
| Overdose deaths 2024 | ~3,100 (provisional, ~35% drop) | CDC NCHS provisional data; Ohio DeWine/ODH release |
| Cuyahoga overdose 2024 | 435 | Cuyahoga County Medical Examiner |
| Medicaid/CHIP peak / 2024 | ~3.5M (early 2023) / ~2.95M | Ohio Dept. of Medicaid; KFF Ohio fact sheet |
| Medicaid "unwinding" disenrollments | 867k+ | CMS / ODM |
| Infant mortality rate (statewide) | ~7.0 per 1,000 | ODH; March of Dimes PeriStats |
| IMR White vs Black | ~5.7 vs ~13.4 | CDC NCHS / ODH |
| Preterm birth rate | ~10.7% | March of Dimes |
| SNAP recipients | ~1.4M | Ohio Dept. of Job & Family Services |

Real, downloadable open data lives at **data.ohio.gov**, the **Ohio Public
Health Data Warehouse**, **Ohio Dept. of Medicaid** dashboards, and **CDC
WONDER**. Swapping the synthetic CSVs for those extracts (same column names)
makes this a live report.
