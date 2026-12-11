# Data Model

The model is a classic **star schema** with two conformed grains that share the
`dim_county` dimension:

| Grain | Date dimension | Fact table(s) |
|-------|----------------|---------------|
| Monthly | `dim_date` | `fact_enrollment` |
| Annual  | `dim_year` | `fact_overdose`, `fact_births` |

Mixing grains is intentional: program enrollment is a monthly operational
metric, while vital-statistics (overdose, births) are published annually by the
Ohio Department of Health. Keeping each at its native grain avoids fake
precision and is closer to how the real source data arrives.

```mermaid
erDiagram
    dim_date     ||--o{ fact_enrollment : DateKey
    dim_county   ||--o{ fact_enrollment : CountyID
    dim_program  ||--o{ fact_enrollment : ProgramID
    dim_year     ||--o{ fact_overdose   : Year
    dim_county   ||--o{ fact_overdose   : CountyID
    dim_year     ||--o{ fact_births     : Year
    dim_county   ||--o{ fact_births     : CountyID
    dim_race     ||--o{ fact_births     : RaceID

    dim_date {
        int DateKey PK
        date FullDate
        int Year
        tinyint MonthNum
        varchar MonthName
        varchar MonthYear
    }
    dim_year {
        int Year PK
        varchar YearLabel
    }
    dim_county {
        int CountyID PK
        varchar CountyName
        int FIPS
        varchar Region
        char AppalachianFlag
        varchar UrbanRuralClass
        int PopulationApprox
    }
    dim_program {
        int ProgramID PK
        varchar ProgramName
        varchar ProgramCategory
    }
    dim_race {
        int RaceID PK
        varchar RaceEthnicity
    }
    fact_enrollment {
        int DateKey FK
        int CountyID FK
        int ProgramID FK
        int Enrollees
    }
    fact_overdose {
        int Year FK
        int CountyID FK
        int Deaths
        int FentanylInvolvedDeaths
        char RateSuppressedFlag
    }
    fact_births {
        int Year FK
        int CountyID FK
        int RaceID FK
        int LiveBirths
        int InfantDeaths
        int PretermBirths
    }
```

## Relationship configuration (Power BI)

| From | To | Cardinality | Cross-filter |
|------|----|-------------|--------------|
| `dim_date[DateKey]` | `fact_enrollment[DateKey]` | 1 : * | Single |
| `dim_county[CountyID]` | `fact_enrollment[CountyID]` | 1 : * | Single |
| `dim_program[ProgramID]` | `fact_enrollment[ProgramID]` | 1 : * | Single |
| `dim_year[Year]` | `fact_overdose[Year]` | 1 : * | Single |
| `dim_county[CountyID]` | `fact_overdose[CountyID]` | 1 : * | Single |
| `dim_year[Year]` | `fact_births[Year]` | 1 : * | Single |
| `dim_county[CountyID]` | `fact_births[CountyID]` | 1 : * | Single |
| `dim_race[RaceID]` | `fact_births[RaceID]` | 1 : * | Single |

- Mark **`dim_date`** as the date table (`FullDate`) so monthly time
  intelligence works on enrollment.
- `dim_year` drives annual slicers; both date dimensions expose a `Year`
  column, so a single **Year** slicer can be synced across pages.
- All relationships are single-direction. No bidirectional filters are needed,
  which keeps the model predictable and fast.
