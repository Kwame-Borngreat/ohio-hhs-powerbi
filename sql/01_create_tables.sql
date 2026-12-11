/* ============================================================================
   01_create_tables.sql
   Ohio Health & Human Services Analytics - star schema (SQL Server / T-SQL)
   ----------------------------------------------------------------------------
   Two conformed grains share dim_county:
     - Monthly grain  (dim_date)  -> fact_enrollment
     - Annual grain   (dim_year)  -> fact_overdose, fact_births
   Run this in a fresh database, e.g.:  CREATE DATABASE OhioHHS;  USE OhioHHS;
   ========================================================================== */

IF OBJECT_ID('dbo.fact_births',     'U') IS NOT NULL DROP TABLE dbo.fact_births;
IF OBJECT_ID('dbo.fact_overdose',   'U') IS NOT NULL DROP TABLE dbo.fact_overdose;
IF OBJECT_ID('dbo.fact_enrollment', 'U') IS NOT NULL DROP TABLE dbo.fact_enrollment;
IF OBJECT_ID('dbo.dim_race',        'U') IS NOT NULL DROP TABLE dbo.dim_race;
IF OBJECT_ID('dbo.dim_program',     'U') IS NOT NULL DROP TABLE dbo.dim_program;
IF OBJECT_ID('dbo.dim_county',      'U') IS NOT NULL DROP TABLE dbo.dim_county;
IF OBJECT_ID('dbo.dim_year',        'U') IS NOT NULL DROP TABLE dbo.dim_year;
IF OBJECT_ID('dbo.dim_date',        'U') IS NOT NULL DROP TABLE dbo.dim_date;
GO

CREATE TABLE dbo.dim_date (
    DateKey      INT          NOT NULL PRIMARY KEY,   -- yyyymmdd of month start
    FullDate     DATE         NOT NULL,
    [Year]       INT          NOT NULL,
    QuarterNum   TINYINT      NOT NULL,
    QuarterName  CHAR(2)      NOT NULL,
    MonthNum     TINYINT      NOT NULL,
    MonthName    VARCHAR(12)  NOT NULL,
    MonthShort   CHAR(3)      NOT NULL,
    MonthYear    VARCHAR(12)  NOT NULL
);
GO

CREATE TABLE dbo.dim_year (
    [Year]    INT         NOT NULL PRIMARY KEY,
    YearLabel VARCHAR(10) NOT NULL
);
GO

CREATE TABLE dbo.dim_county (
    CountyID         INT          NOT NULL PRIMARY KEY,
    CountyName       VARCHAR(40)  NOT NULL,
    FIPS             INT          NOT NULL,
    Region           VARCHAR(12)  NOT NULL,
    AppalachianFlag  CHAR(1)      NOT NULL,
    UrbanRuralClass  VARCHAR(20)  NOT NULL,
    PopulationApprox INT          NOT NULL
);
GO

CREATE TABLE dbo.dim_program (
    ProgramID       INT          NOT NULL PRIMARY KEY,
    ProgramName     VARCHAR(30)  NOT NULL,
    ProgramCategory VARCHAR(40)  NOT NULL
);
GO

CREATE TABLE dbo.dim_race (
    RaceID        INT         NOT NULL PRIMARY KEY,
    RaceEthnicity VARCHAR(30) NOT NULL
);
GO

CREATE TABLE dbo.fact_enrollment (
    DateKey   INT NOT NULL,
    CountyID  INT NOT NULL,
    ProgramID INT NOT NULL,
    Enrollees INT NOT NULL,
    CONSTRAINT PK_fact_enrollment PRIMARY KEY (DateKey, CountyID, ProgramID),
    CONSTRAINT FK_enr_date    FOREIGN KEY (DateKey)   REFERENCES dbo.dim_date(DateKey),
    CONSTRAINT FK_enr_county  FOREIGN KEY (CountyID)  REFERENCES dbo.dim_county(CountyID),
    CONSTRAINT FK_enr_program FOREIGN KEY (ProgramID) REFERENCES dbo.dim_program(ProgramID)
);
GO

CREATE TABLE dbo.fact_overdose (
    [Year]                  INT     NOT NULL,
    CountyID                INT     NOT NULL,
    Deaths                  INT     NOT NULL,
    FentanylInvolvedDeaths  INT     NOT NULL,
    RateSuppressedFlag      CHAR(1) NOT NULL,
    CONSTRAINT PK_fact_overdose PRIMARY KEY ([Year], CountyID),
    CONSTRAINT FK_od_year   FOREIGN KEY ([Year])   REFERENCES dbo.dim_year([Year]),
    CONSTRAINT FK_od_county FOREIGN KEY (CountyID) REFERENCES dbo.dim_county(CountyID)
);
GO

CREATE TABLE dbo.fact_births (
    [Year]        INT NOT NULL,
    CountyID      INT NOT NULL,
    RaceID        INT NOT NULL,
    LiveBirths    INT NOT NULL,
    InfantDeaths  INT NOT NULL,
    PretermBirths INT NOT NULL,
    CONSTRAINT PK_fact_births PRIMARY KEY ([Year], CountyID, RaceID),
    CONSTRAINT FK_b_year   FOREIGN KEY ([Year])   REFERENCES dbo.dim_year([Year]),
    CONSTRAINT FK_b_county FOREIGN KEY (CountyID) REFERENCES dbo.dim_county(CountyID),
    CONSTRAINT FK_b_race   FOREIGN KEY (RaceID)   REFERENCES dbo.dim_race(RaceID)
);
GO

CREATE INDEX IX_enr_program ON dbo.fact_enrollment (ProgramID) INCLUDE (Enrollees);
CREATE INDEX IX_od_county   ON dbo.fact_overdose (CountyID)    INCLUDE (Deaths);
GO
