/* ============================================================================
   03_validation_checks.sql
   Data-quality, referential-integrity, and reconciliation checks.
   ----------------------------------------------------------------------------
   This is the "did the data load correctly and does it make business sense?"
   layer - the same source-to-report validation an analyst runs before any
   report is trusted. Every check returns 0 rows / PASS when healthy.
   ========================================================================== */

PRINT '=== 1. Row-count checks (expected vs actual) ===';
SELECT 'dim_date'        AS [Table], COUNT(*) AS Rows, 84    AS Expected FROM dbo.dim_date
UNION ALL SELECT 'dim_county',  COUNT(*), 88    FROM dbo.dim_county
UNION ALL SELECT 'dim_program', COUNT(*), 4     FROM dbo.dim_program
UNION ALL SELECT 'dim_race',    COUNT(*), 4     FROM dbo.dim_race
UNION ALL SELECT 'dim_year',    COUNT(*), 7     FROM dbo.dim_year
UNION ALL SELECT 'fact_enrollment', COUNT(*), 29568 FROM dbo.fact_enrollment
UNION ALL SELECT 'fact_overdose',   COUNT(*), 616   FROM dbo.fact_overdose
UNION ALL SELECT 'fact_births',     COUNT(*), 2464  FROM dbo.fact_births;

PRINT '=== 2. Referential integrity (orphan fact rows -> should be empty) ===';
SELECT 'enrollment->date'   AS Orphan, f.* FROM dbo.fact_enrollment f
    LEFT JOIN dbo.dim_date d ON d.DateKey = f.DateKey WHERE d.DateKey IS NULL;
SELECT 'enrollment->county' AS Orphan, f.* FROM dbo.fact_enrollment f
    LEFT JOIN dbo.dim_county c ON c.CountyID = f.CountyID WHERE c.CountyID IS NULL;
SELECT 'overdose->county'   AS Orphan, f.* FROM dbo.fact_overdose f
    LEFT JOIN dbo.dim_county c ON c.CountyID = f.CountyID WHERE c.CountyID IS NULL;
SELECT 'births->race'       AS Orphan, f.* FROM dbo.fact_births f
    LEFT JOIN dbo.dim_race r ON r.RaceID = f.RaceID WHERE r.RaceID IS NULL;

PRINT '=== 3. Business-rule checks (violations -> should be empty) ===';
-- Fentanyl deaths can never exceed total overdose deaths.
SELECT 'fentanyl > deaths' AS Rule, * FROM dbo.fact_overdose
    WHERE FentanylInvolvedDeaths > Deaths;
-- Infant deaths can never exceed live births.
SELECT 'infant deaths > births' AS Rule, * FROM dbo.fact_births
    WHERE InfantDeaths > LiveBirths;
-- No negative measures anywhere.
SELECT 'negative enrollees' AS Rule, * FROM dbo.fact_enrollment WHERE Enrollees < 0;
-- Suppression flag must agree with the < 10 rule.
SELECT 'suppression mismatch' AS Rule, * FROM dbo.fact_overdose
    WHERE (Deaths < 10 AND RateSuppressedFlag <> 'Y')
       OR (Deaths >= 10 AND RateSuppressedFlag <> 'N');

PRINT '=== 4. Statewide reconciliation vs published anchors ===';
SELECT f.[Year],
       SUM(f.Deaths)                          AS StatewideDeaths,
       CASE f.[Year] WHEN 2022 THEN 4915 WHEN 2023 THEN 4452
                     WHEN 2024 THEN 3100 ELSE NULL END AS PublishedApprox
FROM dbo.fact_overdose f
GROUP BY f.[Year] ORDER BY f.[Year];

SELECT b.[Year],
       CAST(1000.0 * SUM(b.InfantDeaths) / NULLIF(SUM(b.LiveBirths),0) AS DECIMAL(4,1))
           AS StatewideIMR_per1000   -- expect ~6.6 - 7.0
FROM dbo.fact_births b
GROUP BY b.[Year] ORDER BY b.[Year];

PRINT '=== 5. Completeness: every county present in every fact-year ===';
SELECT y.[Year], COUNT(DISTINCT o.CountyID) AS CountiesWithOverdose, 88 AS Expected
FROM dbo.dim_year y
LEFT JOIN dbo.fact_overdose o ON o.[Year] = y.[Year]
GROUP BY y.[Year]
HAVING COUNT(DISTINCT o.CountyID) <> 88;   -- rows here = a gap to investigate
