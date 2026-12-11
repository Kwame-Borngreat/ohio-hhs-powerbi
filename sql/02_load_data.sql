/* ============================================================================
   02_load_data.sql
   Load the generated CSVs into the star schema.
   ----------------------------------------------------------------------------
   Adjust the file paths below to where you cloned the repo. BULK INSERT needs
   the SQL Server service account to have read access to the folder.
   (If you load straight into Power BI from the CSVs you can skip this file.)
   ========================================================================== */

DECLARE @root NVARCHAR(260) = N'C:\path\to\ohio-hhs-powerbi\data\';  -- <-- EDIT

-- Dimensions ---------------------------------------------------------------
BULK INSERT dbo.dim_date    FROM 'C:\path\to\ohio-hhs-powerbi\data\dim_date.csv'
    WITH (FIRSTROW=2, FIELDTERMINATOR=',', ROWTERMINATOR='0x0a', TABLOCK);
BULK INSERT dbo.dim_year    FROM 'C:\path\to\ohio-hhs-powerbi\data\dim_year.csv'
    WITH (FIRSTROW=2, FIELDTERMINATOR=',', ROWTERMINATOR='0x0a', TABLOCK);
BULK INSERT dbo.dim_county  FROM 'C:\path\to\ohio-hhs-powerbi\data\dim_county.csv'
    WITH (FIRSTROW=2, FIELDTERMINATOR=',', ROWTERMINATOR='0x0a', TABLOCK);
BULK INSERT dbo.dim_program FROM 'C:\path\to\ohio-hhs-powerbi\data\dim_program.csv'
    WITH (FIRSTROW=2, FIELDTERMINATOR=',', ROWTERMINATOR='0x0a', TABLOCK);
BULK INSERT dbo.dim_race    FROM 'C:\path\to\ohio-hhs-powerbi\data\dim_race.csv'
    WITH (FIRSTROW=2, FIELDTERMINATOR=',', ROWTERMINATOR='0x0a', TABLOCK);

-- Facts --------------------------------------------------------------------
BULK INSERT dbo.fact_enrollment FROM 'C:\path\to\ohio-hhs-powerbi\data\fact_enrollment.csv'
    WITH (FIRSTROW=2, FIELDTERMINATOR=',', ROWTERMINATOR='0x0a', TABLOCK);
BULK INSERT dbo.fact_overdose   FROM 'C:\path\to\ohio-hhs-powerbi\data\fact_overdose.csv'
    WITH (FIRSTROW=2, FIELDTERMINATOR=',', ROWTERMINATOR='0x0a', TABLOCK);
BULK INSERT dbo.fact_births     FROM 'C:\path\to\ohio-hhs-powerbi\data\fact_births.csv'
    WITH (FIRSTROW=2, FIELDTERMINATOR=',', ROWTERMINATOR='0x0a', TABLOCK);
GO

PRINT 'Load complete. Run 03_validation_checks.sql to verify.';
