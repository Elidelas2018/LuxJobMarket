
USE master;
GO

IF DB_ID(N'LuxJobMarketDW') IS NULL
BEGIN
    CREATE DATABASE LuxJobMarketDW;
    PRINT 'Base LuxJobMarketDW créée avec succès.';
END
ELSE
BEGIN
    PRINT 'La base LuxJobMarketDW existe déjà.';
END;
GO

SELECT
    name,
    state_desc,
    create_date
FROM sys.databases
WHERE name = N'LuxJobMarketDW';
GO
