
USE LuxJobMarketDW;
GO

IF SCHEMA_ID(N'dw') IS NULL
BEGIN
    EXEC(N'CREATE SCHEMA dw AUTHORIZATION dbo;');
    PRINT 'Schema dw créé avec succès.';
END
ELSE
BEGIN
    PRINT 'Le schema dw existe déjà.';
END;
GO

SELECT
    name AS schema_name
FROM sys.schemas
WHERE name = N'dw';
GO
