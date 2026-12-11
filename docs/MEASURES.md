# DAX Measures

Create a dedicated `_Measures` table (Home → Enter Data → empty table named
`_Measures`) and add the measures below. Names are grouped by display folder.

## Enrollment

```dax
Total Enrollees =
    SUM ( fact_enrollment[Enrollees] )

Avg Monthly Enrollees =
    AVERAGEX ( VALUES ( dim_date[DateKey] ), [Total Enrollees] )

Medicaid Enrollees =
    CALCULATE ( [Avg Monthly Enrollees], dim_program[ProgramName] = "Medicaid" )

SNAP Enrollees =
    CALCULATE ( [Avg Monthly Enrollees], dim_program[ProgramName] = "SNAP" )

Medicaid % of Population =
    DIVIDE (
        [Medicaid Enrollees],
        SUM ( dim_county[PopulationApprox] )
    )

Medicaid YoY % =
VAR Curr = [Medicaid Enrollees]
VAR Prior =
    CALCULATE ( [Medicaid Enrollees], DATEADD ( dim_date[FullDate], -1, YEAR ) )
RETURN
    DIVIDE ( Curr - Prior, Prior )

Medicaid Peak (period) =
    MAXX ( VALUES ( dim_date[MonthYear] ), [Medicaid Enrollees] )

-- How far the current month sits below the all-time peak (the "unwinding" gap).
Medicaid vs Peak =
    [Medicaid Enrollees]
        - CALCULATE ( [Medicaid Peak (period)], ALL ( dim_date ) )
```

## Overdose

```dax
Total OD Deaths =
    SUM ( fact_overdose[Deaths] )

Fentanyl Deaths =
    SUM ( fact_overdose[FentanylInvolvedDeaths] )

Fentanyl % of OD =
    DIVIDE ( [Fentanyl Deaths], [Total OD Deaths] )

OD Deaths per 100k =
    DIVIDE ( [Total OD Deaths], SUM ( dim_county[PopulationApprox] ) ) * 100000

OD Deaths YoY % =
VAR Curr = [Total OD Deaths]
VAR Prior =
    CALCULATE ( [Total OD Deaths], dim_year[Year] = SELECTEDVALUE ( dim_year[Year] ) - 1 )
RETURN
    DIVIDE ( Curr - Prior, Prior )

-- Respect ODH suppression: hide a single county-year with fewer than 10 deaths.
OD Deaths (display) =
VAR d = [Total OD Deaths]
RETURN IF ( HASONEVALUE ( dim_county[CountyName] ) && d < 10, BLANK (), d )
```

## Maternal & Infant Health

```dax
Live Births =
    SUM ( fact_births[LiveBirths] )

Infant Deaths =
    SUM ( fact_births[InfantDeaths] )

Infant Mortality Rate =          -- per 1,000 live births
    DIVIDE ( [Infant Deaths], [Live Births] ) * 1000

Preterm Birth % =
    DIVIDE ( SUM ( fact_births[PretermBirths] ), [Live Births] )

IMR - Black =
    CALCULATE ( [Infant Mortality Rate], dim_race[RaceEthnicity] = "Black, non-Hispanic" )

IMR - White =
    CALCULATE ( [Infant Mortality Rate], dim_race[RaceEthnicity] = "White, non-Hispanic" )

-- The disparity, expressed as a ratio (Ohio's persistent ~2.4x gap).
Black-White IMR Ratio =
    DIVIDE ( [IMR - Black], [IMR - White] )
```

## Utility / formatting

```dax
Selected Year =
    SELECTEDVALUE ( dim_year[Year], MAX ( dim_year[Year] ) )

Last Refresh =
    "Data: synthetic - generated " & FORMAT ( TODAY (), "mmm d, yyyy" )
```

> **Suppression note.** Real ODH county tables suppress rates built on fewer
> than 10 deaths. `OD Deaths (display)` reproduces that rule so the report never
> exposes a small-count single-county figure that wouldn't be publishable.
