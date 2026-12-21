
USE LuxJobMarketDW;
GO

SET NOCOUNT ON;
SET XACT_ABORT ON;

BEGIN TRY
    BEGIN TRANSACTION;

    /* =====================================================
       1. DIMENSION DATE
       Une ligne par combinaison année-mois valide
       DateKey = YYYYMM
       ===================================================== */

    ;WITH SourceDates AS
    (
        SELECT DISTINCT
            TRY_CONVERT(INT, NULLIF(LTRIM(RTRIM(YearRaw)), ''))
                AS CalendarYear,
            TRY_CONVERT(INT, NULLIF(LTRIM(RTRIM(MonthRaw)), ''))
                AS MonthNumber
        FROM stg.VacancySkills
    )
    INSERT INTO dw.DimDate
        (DateKey, CalendarYear, MonthNumber, YearMonth)
    SELECT
        CalendarYear * 100 + MonthNumber,
        CalendarYear,
        MonthNumber,
        CONCAT(
            CalendarYear, '-',
            RIGHT('0' + CONVERT(VARCHAR(2), MonthNumber), 2)
        )
    FROM SourceDates AS src
    WHERE CalendarYear BETWEEN 1900 AND 2100
      AND MonthNumber BETWEEN 1 AND 12
      AND NOT EXISTS
      (
          SELECT 1
          FROM dw.DimDate AS d
          WHERE d.DateKey = CalendarYear * 100 + MonthNumber
      );

    PRINT 'DimDate chargee.';


    /* =====================================================
       2. DIMENSION CANTON
       ===================================================== */

    ;WITH SourceCantons AS
    (
        SELECT DISTINCT
            LEFT(LTRIM(RTRIM(CantonRaw)), 100) AS CantonName
        FROM stg.VacancySkills
        WHERE NULLIF(LTRIM(RTRIM(CantonRaw)), '') IS NOT NULL
    )
    INSERT INTO dw.DimCanton (CantonName)
    SELECT src.CantonName
    FROM SourceCantons AS src
    WHERE src.CantonName <> N'Unknown'
      AND NOT EXISTS
      (
          SELECT 1
          FROM dw.DimCanton AS d
          WHERE d.CantonName = src.CantonName
      );

    PRINT 'DimCanton chargee.';


    /* =====================================================
       3. DIMENSION OCCUPATION
       ===================================================== */

    ;WITH SourceOccupations AS
    (
        SELECT
            LEFT(LTRIM(RTRIM(OccupationCode)), 30)
                AS OccupationCode,
            LEFT(MAX(NULLIF(LTRIM(RTRIM(OccupationLabel)), '')), 255)
                AS OccupationLabel
        FROM stg.VacancySkills
        WHERE NULLIF(LTRIM(RTRIM(OccupationCode)), '') IS NOT NULL
        GROUP BY LEFT(LTRIM(RTRIM(OccupationCode)), 30)
    )
    INSERT INTO dw.DimOccupation
        (OccupationCode, OccupationLabel)
    SELECT src.OccupationCode, src.OccupationLabel
    FROM SourceOccupations AS src
    WHERE src.OccupationCode <> N'UNKNOWN'
      AND NOT EXISTS
      (
          SELECT 1
          FROM dw.DimOccupation AS d
          WHERE d.OccupationCode = src.OccupationCode
      );

    PRINT 'DimOccupation chargee.';


    /* =====================================================
       4. DIMENSION SECTEUR NACE
       ===================================================== */

    ;WITH SourceSectors AS
    (
        SELECT
            LEFT(LTRIM(RTRIM(NaceCode)), 20) AS NaceCode,
            LEFT(MAX(NULLIF(LTRIM(RTRIM(NaceLabel)), '')), 255)
                AS NaceLabel
        FROM stg.VacancySkills
        WHERE NULLIF(LTRIM(RTRIM(NaceCode)), '') IS NOT NULL
        GROUP BY LEFT(LTRIM(RTRIM(NaceCode)), 20)
    )
    INSERT INTO dw.DimSector (NaceCode, NaceLabel)
    SELECT src.NaceCode, src.NaceLabel
    FROM SourceSectors AS src
    WHERE src.NaceCode <> N'UNKNOWN'
      AND NOT EXISTS
      (
          SELECT 1
          FROM dw.DimSector AS d
          WHERE d.NaceCode = src.NaceCode
      );

    PRINT 'DimSector chargee.';


    /* =====================================================
       5. DIMENSION COMPETENCE
       On retient les URI non vides et uniques.
       ===================================================== */

    ;WITH SourceSkills AS
    (
        SELECT
            LEFT(LTRIM(RTRIM(SkillURI)), 500) AS SkillURI,
            LEFT(MAX(NULLIF(LTRIM(RTRIM(SkillName)), '')), 255)
                AS SkillName
        FROM stg.VacancySkills
        WHERE NULLIF(LTRIM(RTRIM(SkillURI)), '') IS NOT NULL
          AND LEN(LTRIM(RTRIM(SkillURI))) <= 500
        GROUP BY LEFT(LTRIM(RTRIM(SkillURI)), 500)
    )
    INSERT INTO dw.DimSkill (SkillURI, SkillName)
    SELECT src.SkillURI, src.SkillName
    FROM SourceSkills AS src
    WHERE src.SkillURI <> N'UNKNOWN'
      AND NOT EXISTS
      (
          SELECT 1
          FROM dw.DimSkill AS d
          WHERE d.SkillURI = src.SkillURI
      );

    PRINT 'DimSkill chargee.';

    COMMIT TRANSACTION;

    PRINT 'Chargement des dimensions termine avec succes.';

END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION;

    THROW;
END CATCH;
GO


/* =========================================================
   CONTROLE : NOMBRE DE MEMBRES DANS CHAQUE DIMENSION
   ========================================================= */

SELECT 'DimDate' AS DimensionName, COUNT_BIG(*) AS TotalRows
FROM dw.DimDate
UNION ALL
SELECT 'DimCanton', COUNT_BIG(*)
FROM dw.DimCanton
UNION ALL
SELECT 'DimOccupation', COUNT_BIG(*)
FROM dw.DimOccupation
UNION ALL
SELECT 'DimSector', COUNT_BIG(*)
FROM dw.DimSector
UNION ALL
SELECT 'DimSkill', COUNT_BIG(*)
FROM dw.DimSkill;
GO
