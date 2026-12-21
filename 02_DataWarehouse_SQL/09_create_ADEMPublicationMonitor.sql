USE LuxJobMarketDW;
GO

IF OBJECT_ID('dbo.ADEMPublicationMonitor', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.ADEMPublicationMonitor
    (
        PublicationId INT IDENTITY(1,1) PRIMARY KEY,

        DatasetId NVARCHAR(100) NOT NULL,
        DatasetTitle NVARCHAR(255) NOT NULL,
        SourceFile NVARCHAR(255) NOT NULL,

        ResourceUrl NVARCHAR(1000) NULL,
        StableUrl NVARCHAR(1000) NULL,

        PublishedAt DATETIME2(0) NULL,
        FileMD5 VARCHAR(32) NULL,
        FileSizeBytes BIGINT NULL,

        FirstDetectedAt DATETIME2(0) NOT NULL
            DEFAULT SYSDATETIME(),

        LastCheckedAt DATETIME2(0) NULL,

        PublicationStatus VARCHAR(30) NOT NULL
            DEFAULT 'A_INTEGRER',

        IntegratedAt DATETIME2(0) NULL,

        IntegratedFileMD5 VARCHAR(32) NULL,

        CONSTRAINT UQ_ADEMPublicationMonitor_Version
            UNIQUE (DatasetId, FileMD5)
    );
END;
GO

-- Enregistrement de la version ADEM actuellement utilisée
IF NOT EXISTS
(
    SELECT 1
    FROM dbo.ADEMPublicationMonitor
    WHERE DatasetId =
        'e570a902-58e1-4ddd-82d3-3fec235ceeab'
      AND FileMD5 = 'a8649b82494e86fc30cb0feed43a2ae5'
)
BEGIN
    INSERT INTO dbo.ADEMPublicationMonitor
    (
        DatasetId,
        DatasetTitle,
        SourceFile,
        ResourceUrl,
        StableUrl,
        PublishedAt,
        FileMD5,
        FileSizeBytes,
        PublicationStatus,
        IntegratedAt,
        IntegratedFileMD5
    )
    VALUES
    (
        'e570a902-58e1-4ddd-82d3-3fec235ceeab',
        'Luxembourg skill vacancy microdata 2025-2026',
        'datasc-skills-vacancies-2025-2026.csv',
        'https://download.data.public.lu/resources/skills-required-in-adem-job-vacancies/20261020-090239/datasc-skills-vacancies-2025-2026.csv',
        'https://data.public.lu/fr/datasets/r/e570a902-58e1-4ddd-82d3-3fec235ceeab',
        '2026-10-20',
        'a8649b82494e86fc30cb0feed43a2ae5',
        126772838,
        'INTEGRE',
        SYSDATETIME(),
        'a8649b82494e86fc30cb0feed43a2ae5'
    );
END;
GO