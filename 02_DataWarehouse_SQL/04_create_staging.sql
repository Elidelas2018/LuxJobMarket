
USE LuxJobMarketDW;
GO

IF SCHEMA_ID(N'stg') IS NULL
BEGIN
    EXEC(N'CREATE SCHEMA stg AUTHORIZATION dbo;');
END;
GO

IF OBJECT_ID(N'stg.VacancySkills', N'U') IS NULL
BEGIN
    CREATE TABLE stg.VacancySkills
    (
        SourceRowID      BIGINT IDENTITY(1,1) NOT NULL,
        VacancyID        NVARCHAR(100) NULL,
        SkillName        NVARCHAR(500) NULL,
        SkillURI         NVARCHAR(1000) NULL,
        PositionsRaw     NVARCHAR(100) NULL,
        MonthRaw         NVARCHAR(100) NULL,
        YearRaw          NVARCHAR(100) NULL,
        CantonRaw        NVARCHAR(255) NULL,
        OccupationCode   NVARCHAR(100) NULL,
        OccupationLabel  NVARCHAR(500) NULL,
        NaceCode         NVARCHAR(100) NULL,
        NaceLabel        NVARCHAR(500) NULL,

        LoadedAt DATETIME2(0) NOT NULL
            CONSTRAINT DF_StgVacancySkills_LoadedAt
            DEFAULT SYSDATETIME(),

        CONSTRAINT PK_StgVacancySkills
            PRIMARY KEY (SourceRowID)
    );
END;
GO

SELECT
    s.name AS SchemaName,
    t.name AS TableName,
    COUNT(c.column_id) AS ColumnCount
FROM sys.tables AS t
INNER JOIN sys.schemas AS s
    ON t.schema_id = s.schema_id
INNER JOIN sys.columns AS c
    ON c.object_id = t.object_id
WHERE s.name = N'stg'
  AND t.name = N'VacancySkills'
GROUP BY s.name, t.name;
GO
