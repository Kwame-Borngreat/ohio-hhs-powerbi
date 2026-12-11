/* ============================================================================
   04_analytics_views.sql
   Reporting views the Power BI model can import directly.
   ========================================================================== */

IF OBJECT_ID('dbo.vw_overdose_trend',   'V') IS NOT NULL DROP VIEW dbo.vw_overdose_trend;
IF OBJECT_ID('dbo.vw_medicaid_county',   'V') IS NOT NULL DROP VIEW dbo.vw_medicaid_county;
IF OBJECT_ID('dbo.vw_imr_by_race',       'V') IS NOT NULL DROP VIEW dbo.vw_imr_by_race;
GO

-- Statewide + county overdose trend with fentanyl share and age-adjusted-style rate.
CREATE VIEW dbo.vw_overdose_trend AS
SELECT  o.[Year],
        c.CountyName,
        c.Region,
        c.AppalachianFlag,
        o.Deaths,
        o.FentanylInvolvedDeaths,
        CAST(100.0 * o.FentanylInvolvedDeaths / NULLIF(o.Deaths,0) AS DECIMAL(5,1)) AS FentanylPct,
        CAST(100000.0 * o.Deaths / NULLIF(c.PopulationApprox,0)    AS DECIMAL(6,1)) AS DeathsPer100k,
        o.RateSuppressedFlag
FROM dbo.fact_overdose o
JOIN dbo.dim_county c ON c.CountyID = o.CountyID;
GO

-- Latest-year Medicaid penetration by county (avg monthly enrollees / population).
CREATE VIEW dbo.vw_medicaid_county AS
SELECT  d.[Year],
        c.CountyName,
        c.Region,
        c.UrbanRuralClass,
        AVG(e.Enrollees)                                              AS AvgMonthlyMedicaid,
        c.PopulationApprox,
        CAST(100.0 * AVG(e.Enrollees) / NULLIF(c.PopulationApprox,0)
             AS DECIMAL(5,1))                                         AS MedicaidPctOfPop
FROM dbo.fact_enrollment e
JOIN dbo.dim_date    d ON d.DateKey  = e.DateKey
JOIN dbo.dim_county  c ON c.CountyID = e.CountyID
WHERE e.ProgramID = 1   -- Medicaid
GROUP BY d.[Year], c.CountyName, c.Region, c.UrbanRuralClass, c.PopulationApprox;
GO

-- Infant mortality rate by race and year (the disparity story).
CREATE VIEW dbo.vw_imr_by_race AS
SELECT  b.[Year],
        r.RaceEthnicity,
        SUM(b.LiveBirths)    AS LiveBirths,
        SUM(b.InfantDeaths)  AS InfantDeaths,
        CAST(1000.0 * SUM(b.InfantDeaths) / NULLIF(SUM(b.LiveBirths),0)
             AS DECIMAL(4,1)) AS IMR_per1000
FROM dbo.fact_births b
JOIN dbo.dim_race r ON r.RaceID = b.RaceID
GROUP BY b.[Year], r.RaceEthnicity;
GO

PRINT 'Views created: vw_overdose_trend, vw_medicaid_county, vw_imr_by_race';
