
USE LuxJobMarketDW;
GO

SET NOCOUNT ON;
SET XACT_ABORT ON;

-- =========================================================
-- 0. SECURITE
-- =========================================================

IF EXISTS (SELECT 1 FROM dw.FactVacancySkill)
BEGIN
    THROW 50001,
        'FactVacancySkill contient deja des lignes. Chargement annule.',
        1;
END;

-- =========================================================
-- 1. VALIDATIONS SOURCE
-- Pas de table temporaire contenant les 545 357 lignes.
-- =========================================================

IF EXISTS
(
    SELECT 1
    FROM stg.VacancySkills
    WHERE NULLIF(LTRIM(RTRIM(VacancyID)), '') IS NULL
       OR LEN(LTRIM(RTRIM(VacancyID))) > 50
)
    THROW 50002, 'Identifiant offre manquant ou trop long.', 1;

IF EXISTS
(
    SELECT 1
    FROM stg.VacancySkills
    WHERE NULLIF(LTRIM(RTRIM(PositionsRaw)), '') IS NOT NULL
      AND TRY_CONVERT(
            INT, NULLIF(LTRIM(RTRIM(PositionsRaw)), '')
          ) IS NULL
)
    THROW 50003, 'Valeur Positions non entiere detectee.', 1;

IF EXISTS
(
    SELECT 1
    FROM stg.VacancySkills
    WHERE TRY_CONVERT(
              INT, NULLIF(LTRIM(RTRIM(PositionsRaw)), '')
          ) <= 0
)
    THROW 50004, 'Valeur Positions nulle ou negative detectee.', 1;

IF EXISTS
(
    SELECT 1
    FROM stg.VacancySkills
    WHERE TRY_CONVERT(INT, NULLIF(LTRIM(RTRIM(YearRaw)), ''))
              NOT BETWEEN 1900 AND 2100
       OR TRY_CONVERT(INT, NULLIF(LTRIM(RTRIM(MonthRaw)), ''))
              NOT BETWEEN 1 AND 12
       OR TRY_CONVERT(INT, NULLIF(LTRIM(RTRIM(YearRaw)), '')) IS NULL
       OR TRY_CONVERT(INT, NULLIF(LTRIM(RTRIM(MonthRaw)), '')) IS NULL
)
    THROW 50005, 'Annee ou mois invalide.', 1;

IF EXISTS
(
    SELECT 1
    FROM stg.VacancySkills AS s
    WHERE NOT EXISTS
    (
        SELECT 1
        FROM dw.DimDate AS d
        WHERE d.DateKey =
            TRY_CONVERT(INT, NULLIF(LTRIM(RTRIM(s.YearRaw)), '')) * 100
          + TRY_CONVERT(INT, NULLIF(LTRIM(RTRIM(s.MonthRaw)), ''))
    )
)
    THROW 50006, 'Une date source est absente de DimDate.', 1;

-- =========================================================
-- 2. CLES UNKNOWN
-- =========================================================

DECLARE @UnknownCantonKey INT;
DECLARE @UnknownOccupationKey INT;
DECLARE @UnknownSectorKey INT;
DECLARE @UnknownSkillKey INT;

SELECT @UnknownCantonKey = CantonKey
FROM dw.DimCanton
WHERE CantonName = N'Unknown';

SELECT @UnknownOccupationKey = OccupationKey
FROM dw.DimOccupation
WHERE OccupationCode = N'UNKNOWN';

SELECT @UnknownSectorKey = SectorKey
FROM dw.DimSector
WHERE NaceCode = N'UNKNOWN';

SELECT @UnknownSkillKey = SkillKey
FROM dw.DimSkill
WHERE SkillURI = N'UNKNOWN';

IF @UnknownCantonKey IS NULL
   OR @UnknownOccupationKey IS NULL
   OR @UnknownSectorKey IS NULL
   OR @UnknownSkillKey IS NULL
    THROW 50007, 'Un membre Unknown est absent des dimensions.', 1;

-- =========================================================
-- 3. TABLE TEMPORAIRE LIMITEE A 5 000 LIGNES
-- =========================================================

IF OBJECT_ID('tempdb..#Batch') IS NOT NULL
    DROP TABLE #Batch;

CREATE TABLE #Batch
(
    SourceRowID BIGINT NOT NULL PRIMARY KEY,
    VacancyID NVARCHAR(1000) NULL,
    SkillURI NVARCHAR(1000) NULL,
    CantonName NVARCHAR(1000) NULL,
    OccupationCode NVARCHAR(1000) NULL,
    NaceCode NVARCHAR(1000) NULL,
    CalendarYear INT NULL,
    MonthNumber INT NULL,
    PositionsValue INT NULL
);

DECLARE @BatchSize INT = 5000;
DECLARE @LastSourceRowID BIGINT = 0;
DECLARE @BatchMaxID BIGINT;
DECLARE @BatchRows INT;
DECLARE @BatchNumber INT = 0;
DECLARE @RowsThisBatch INT;
DECLARE @TotalInserted BIGINT = 0;

-- =========================================================
-- 4. CHARGEMENT PAR LOTS
-- Une seule transaction globale pour eviter un chargement partiel.
-- =========================================================

BEGIN TRY
    BEGIN TRANSACTION;

    WHILE 1 = 1
    BEGIN
        TRUNCATE TABLE #Batch;

        INSERT INTO #Batch
        (
            SourceRowID,
            VacancyID,
            SkillURI,
            CantonName,
            OccupationCode,
            NaceCode,
            CalendarYear,
            MonthNumber,
            PositionsValue
        )
        SELECT TOP (@BatchSize)
            s.SourceRowID,
            NULLIF(LTRIM(RTRIM(s.VacancyID)), ''),
            NULLIF(LTRIM(RTRIM(s.SkillURI)), ''),
            NULLIF(LTRIM(RTRIM(s.CantonRaw)), ''),
            NULLIF(LTRIM(RTRIM(s.OccupationCode)), ''),
            NULLIF(LTRIM(RTRIM(s.NaceCode)), ''),
            TRY_CONVERT(INT, NULLIF(LTRIM(RTRIM(s.YearRaw)), '')),
            TRY_CONVERT(INT, NULLIF(LTRIM(RTRIM(s.MonthRaw)), '')),
            TRY_CONVERT(INT, NULLIF(LTRIM(RTRIM(s.PositionsRaw)), ''))
        FROM stg.VacancySkills AS s
        WHERE s.SourceRowID > @LastSourceRowID
        ORDER BY s.SourceRowID;

        SELECT
            @BatchRows = COUNT(*),
            @BatchMaxID = MAX(SourceRowID)
        FROM #Batch;

        IF @BatchRows = 0
            BREAK;

        INSERT INTO dw.FactVacancySkill
        (
            SourceVacancyID,
            DateKey,
            CantonKey,
            OccupationKey,
            SectorKey,
            SkillKey,
            Positions
        )
        SELECT
            CONVERT(VARCHAR(50), b.VacancyID),
            b.CalendarYear * 100 + b.MonthNumber,
            COALESCE(c.CantonKey, @UnknownCantonKey),
            COALESCE(o.OccupationKey, @UnknownOccupationKey),
            COALESCE(sec.SectorKey, @UnknownSectorKey),
            COALESCE(sk.SkillKey, @UnknownSkillKey),
            b.PositionsValue
        FROM #Batch AS b
        LEFT JOIN dw.DimCanton AS c
            ON c.CantonName = LEFT(b.CantonName, 100)
        LEFT JOIN dw.DimOccupation AS o
            ON o.OccupationCode = LEFT(b.OccupationCode, 30)
        LEFT JOIN dw.DimSector AS sec
            ON sec.NaceCode = LEFT(b.NaceCode, 20)
        LEFT JOIN dw.DimSkill AS sk
            ON sk.SkillURI = b.SkillURI
        OPTION (LOOP JOIN, MAXDOP 1);

        SET @RowsThisBatch = @@ROWCOUNT;
        SET @TotalInserted = @TotalInserted + @RowsThisBatch;
        SET @LastSourceRowID = @BatchMaxID;
        SET @BatchNumber = @BatchNumber + 1;

        RAISERROR(
            N'Lot %d termine : %d lignes. Total traite : %I64d',
            0, 1,
            @BatchNumber,
            @RowsThisBatch,
            @TotalInserted
        ) WITH NOWAIT;
    END;

    COMMIT TRANSACTION;

    PRINT 'Chargement de la table de faits termine.';

END TRY
BEGIN CATCH
    IF XACT_STATE() <> 0
        ROLLBACK TRANSACTION;

    THROW;
END CATCH;

-- =========================================================
-- 5. CONTROLE FINAL
-- =========================================================

SELECT
    COUNT_BIG(*) AS TotalFactRows
FROM dw.FactVacancySkill;

SELECT
    @BatchNumber AS NombreDeLots,
    @TotalInserted AS LignesInserees;
GO
