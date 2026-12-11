# Build Guide — assembling the `.pbix`

The repository ships the **data, model, measures, and theme** so the report is
fully reproducible. The `.pbix` itself is a binary that only Power BI Desktop
can author, so follow these steps once to generate it. Budget ~30–45 minutes.

> Prefer not to install Power BI? Open `dashboard_preview/index.html` for a
> live, interactive rendering of the same four pages.

## 0. Prerequisites
- [Power BI Desktop](https://www.microsoft.com/power-platform/products/power-bi/desktop) (free, Windows).
- This repo cloned locally. Run `python scripts/generate_data.py` if `/data` is empty.

## 1. Load the data
Either source works; CSV is fastest to get started.

**Option A — CSVs (no database):** Home → Get data → Text/CSV → load each of the
eight files in `/data`.

**Option B — SQL Server:** run `sql/01`–`04` against a database, then Home →
Get data → SQL Server and import the five dimensions, three facts, and the three
`vw_*` views.

## 2. Set data types (Power Query)
- `DateKey`, `Year`, all `*ID`, and every measure column → **Whole number**.
- `FullDate` → **Date**.
- Flags/names → **Text**.
- Close & Apply.

## 3. Build relationships (Model view)
Create the seven relationships in [`docs/DATA_MODEL.md`](DATA_MODEL.md). Then
select `dim_date` → Table tools → **Mark as date table** → `FullDate`.

## 4. Add measures
Create an empty table named `_Measures`, then paste each measure from
[`docs/MEASURES.md`](MEASURES.md). Assign display folders (Enrollment, Overdose,
Maternal & Infant Health) to keep the field list tidy.

## 5. Apply the theme
View → Themes → Browse for themes → `powerbi/ohio_hhs_theme.json`.

## 6. Build the four report pages

**Page 1 — Statewide Overview**
- KPI cards: `Medicaid Enrollees`, `Total OD Deaths` (Year = 2024),
  `Infant Mortality Rate`, `SNAP Enrollees`.
- Line chart: `Total OD Deaths` by `dim_year[Year]`.
- Line chart: `Medicaid Enrollees` by `dim_date[MonthYear]` (shows the
  pandemic rise and the 2023–24 unwinding drop).
- Year + Region slicers (sync across pages via View → Sync slicers).

**Page 2 — Overdose & the Opioid Crisis**
- Filled map: `OD Deaths per 100k` by `CountyName` (Location = CountyName,
  legend by `Region`).
- Bar: top 15 counties by `Total OD Deaths`.
- Area: `Total OD Deaths` vs `Fentanyl Deaths` by year.
- Card: `Fentanyl % of OD`. Slicer: `AppalachianFlag`.

**Page 3 — Maternal & Infant Health**
- Clustered column: `Infant Mortality Rate` by `Year`, legend `RaceEthnicity`
  (the disparity is the headline).
- Cards: `IMR - Black`, `IMR - White`, `Black-White IMR Ratio`.
- Line: `Preterm Birth %` by year. Map or bar: IMR by county.

**Page 4 — Safety-Net Enrollment**
- Line: `Avg Monthly Enrollees` by `MonthYear`, legend `ProgramName`.
- Matrix: `County` rows × `Program` columns, values `Avg Monthly Enrollees`.
- Card: `Medicaid % of Population`. Bar: `Medicaid vs Peak` by county.

## 7. Polish & publish
- Add a title bar, consistent fonts, and a footnote: *“Synthetic data — see
  README.”*
- Enable tooltips and drill-through from Overview → county detail.
- Save as `Ohio_HHS_Analytics.pbix` in `/powerbi`.
- (Optional) Publish to the Power BI Service and export a PDF into `/assets`
  for the README preview.

## 8. Capture screenshots
Export each page (File → Export → PDF, or screenshot) into `/assets` and link
them from the README so GitHub visitors see the report without opening it.
