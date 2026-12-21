
USE LuxJobMarketDW;
GO

IF OBJECT_ID('dbo.ETLExecutionLog', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.ETLExecutionLog
    (
        ExecutionId INT IDENTITY(1,1) PRIMARY KEY,
        StartedAt DATETIME2(0) NOT NULL,
        CompletedAt DATETIME2(0) NULL,
        ExecutionStatus VARCHAR(20) NOT NULL,
        SourceFile NVARCHAR(255) NULL,
        RowsRead INT NULL,
        RowsInserted INT NULL,
        ErrorMessage NVARCHAR(MAX) NULL,
        TypeProcess NVARCHAR(100) NULL
    );

    CREATE INDEX IX_ETLExecutionLog_CompletedAt
        ON dbo.ETLExecutionLog (CompletedAt DESC);
END;
GO
