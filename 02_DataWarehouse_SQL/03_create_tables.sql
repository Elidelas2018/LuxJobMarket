
USE LuxJobMarketDW;
GO

/* ============================================
   1. DIMENSION : DATE
   Grain : une ligne par mois
   DateKey = AAAAMM, par exemple 202503
   ============================================ */

IF OBJECT_ID(N'dw.DimDate', N'U') IS NULL
BEGIN
    CREATE TABLE dw.DimDate
    (
        DateKey       INT          NOT NULL,
        CalendarYear  SMALLINT     NOT NULL,
        MonthNumber   TINYINT      NOT NULL,
        YearMonth     CHAR(7)      NOT NULL,

        CONSTRAINT PK_DimDate
            PRIMARY KEY (DateKey),

        CONSTRAINT UQ_DimDate_YearMonth
            UNIQUE (YearMonth),

        CONSTRAINT CK_DimDate_Month
            CHECK (MonthNumber BETWEEN 1 AND 12)
    );
END;
GO

/* ============================================
   2. DIMENSION : CANTON
   ============================================ */

IF OBJECT_ID(N'dw.DimCanton', N'U') IS NULL
BEGIN
    CREATE TABLE dw.DimCanton
    (
        CantonKey   INT IDENTITY(1,1) NOT NULL,
        CantonName  NVARCHAR(100)     NOT NULL,

        CONSTRAINT PK_DimCanton
            PRIMARY KEY (CantonKey),

        CONSTRAINT UQ_DimCanton_Name
            UNIQUE (CantonName)
    );
END;
GO

/* ============================================
   3. DIMENSION : OCCUPATION
   ============================================ */

IF OBJECT_ID(N'dw.DimOccupation', N'U') IS NULL
BEGIN
    CREATE TABLE dw.DimOccupation
    (
        OccupationKey    INT IDENTITY(1,1) NOT NULL,
        OccupationCode   NVARCHAR(30)      NOT NULL,
        OccupationLabel  NVARCHAR(255)     NULL,

        CONSTRAINT PK_DimOccupation
            PRIMARY KEY (OccupationKey),

        CONSTRAINT UQ_DimOccupation_Code
            UNIQUE (OccupationCode)
    );
END;
GO

/* ============================================
   4. DIMENSION : SECTEUR NACE
   ============================================ */

IF OBJECT_ID(N'dw.DimSector', N'U') IS NULL
BEGIN
    CREATE TABLE dw.DimSector
    (
        SectorKey  INT IDENTITY(1,1) NOT NULL,
        NaceCode   NVARCHAR(20)      NOT NULL,
        NaceLabel  NVARCHAR(255)     NULL,

        CONSTRAINT PK_DimSector
            PRIMARY KEY (SectorKey),

        CONSTRAINT UQ_DimSector_Code
            UNIQUE (NaceCode)
    );
END;
GO

/* ============================================
   5. DIMENSION : COMPETENCE
   ============================================ */

IF OBJECT_ID(N'dw.DimSkill', N'U') IS NULL
BEGIN
    CREATE TABLE dw.DimSkill
    (
        SkillKey   INT IDENTITY(1,1) NOT NULL,
        SkillURI   NVARCHAR(500)     NOT NULL,
        SkillName  NVARCHAR(255)     NULL,

        CONSTRAINT PK_DimSkill
            PRIMARY KEY (SkillKey),

        CONSTRAINT UQ_DimSkill_URI
            UNIQUE (SkillURI)
    );
END;
GO

/* ============================================
   6. TABLE DE FAITS : OFFRE - COMPETENCE

   Une ligne représente une association source
   offre/compétence.

   Attention : Positions ne doit pas être
   additionné directement sur toutes les lignes,
   car il peut se répéter pour une même offre.
   ============================================ */

IF OBJECT_ID(N'dw.FactVacancySkill', N'U') IS NULL
BEGIN
    CREATE TABLE dw.FactVacancySkill
    (
        FactRowKey       BIGINT IDENTITY(1,1) NOT NULL,
        SourceVacancyID  VARCHAR(50)          NOT NULL,

        DateKey          INT                  NOT NULL,
        CantonKey        INT                  NOT NULL,
        OccupationKey    INT                  NOT NULL,
        SectorKey        INT                  NOT NULL,
        SkillKey         INT                  NOT NULL,

        Positions        INT                  NULL,

        LoadedAt         DATETIME2(0) NOT NULL
            CONSTRAINT DF_FactVacancySkill_LoadedAt
            DEFAULT SYSDATETIME(),

        CONSTRAINT PK_FactVacancySkill
            PRIMARY KEY (FactRowKey),

        CONSTRAINT FK_FactVacancySkill_Date
            FOREIGN KEY (DateKey)
            REFERENCES dw.DimDate(DateKey),

        CONSTRAINT FK_FactVacancySkill_Canton
            FOREIGN KEY (CantonKey)
            REFERENCES dw.DimCanton(CantonKey),

        CONSTRAINT FK_FactVacancySkill_Occupation
            FOREIGN KEY (OccupationKey)
            REFERENCES dw.DimOccupation(OccupationKey),

        CONSTRAINT FK_FactVacancySkill_Sector
            FOREIGN KEY (SectorKey)
            REFERENCES dw.DimSector(SectorKey),

        CONSTRAINT FK_FactVacancySkill_Skill
            FOREIGN KEY (SkillKey)
            REFERENCES dw.DimSkill(SkillKey),

        CONSTRAINT CK_FactVacancySkill_Positions
            CHECK (Positions IS NULL OR Positions > 0)
    );
END;
GO

/* ============================================
   7. MEMBRES "UNKNOWN" DES DIMENSIONS

   Ils permettront de représenter explicitement
   certaines valeurs inconnues lors du chargement.
   ============================================ */

IF NOT EXISTS (
    SELECT 1
    FROM dw.DimCanton
    WHERE CantonName = N'Unknown'
)
BEGIN
    INSERT INTO dw.DimCanton (CantonName)
    VALUES (N'Unknown');
END;

IF NOT EXISTS (
    SELECT 1
    FROM dw.DimOccupation
    WHERE OccupationCode = N'UNKNOWN'
)
BEGIN
    INSERT INTO dw.DimOccupation
        (OccupationCode, OccupationLabel)
    VALUES
        (N'UNKNOWN', N'Unknown occupation');
END;

IF NOT EXISTS (
    SELECT 1
    FROM dw.DimSector
    WHERE NaceCode = N'UNKNOWN'
)
BEGIN
    INSERT INTO dw.DimSector
        (NaceCode, NaceLabel)
    VALUES
        (N'UNKNOWN', N'Unknown sector');
END;

IF NOT EXISTS (
    SELECT 1
    FROM dw.DimSkill
    WHERE SkillURI = N'UNKNOWN'
)
BEGIN
    INSERT INTO dw.DimSkill
        (SkillURI, SkillName)
    VALUES
        (N'UNKNOWN', N'Unknown skill');
END;
GO

/* ============================================
   8. VERIFICATION DES TABLES
   ============================================ */

SELECT
    s.name AS SchemaName,
    t.name AS TableName
FROM sys.tables AS t
INNER JOIN sys.schemas AS s
    ON t.schema_id = s.schema_id
WHERE s.name = N'dw'
ORDER BY t.name;
GO
