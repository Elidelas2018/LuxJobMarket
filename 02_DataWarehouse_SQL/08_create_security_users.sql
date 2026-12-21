
-- ============================================
-- LUXJOBMARKET - MODULE DE SECURITE
-- ============================================
USE LuxJobMarketDW

GO

IF NOT EXISTS (
    SELECT 1 FROM sys.schemas WHERE name = 'sec'
)
    EXEC('CREATE SCHEMA sec');
GO

-- 1. Table des utilisateurs
CREATE TABLE sec.Users (
    UserID INT IDENTITY(1,1) PRIMARY KEY,
    LoginName NVARCHAR(255) NOT NULL UNIQUE,
    DisplayName NVARCHAR(150) NOT NULL,
    Email NVARCHAR(255) NULL,
    IsActive BIT NOT NULL DEFAULT 1,
    CreatedAt DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    UpdatedAt DATETIME2 NULL
);
GO

-- 2. Table des rôles
CREATE TABLE sec.Roles (
    RoleID INT IDENTITY(1,1) PRIMARY KEY,
    RoleCode VARCHAR(30) NOT NULL UNIQUE,
    RoleName NVARCHAR(100) NOT NULL,
    Description NVARCHAR(255) NULL
);
GO

-- 3. Attribution des rôles
CREATE TABLE sec.UserRoles (
    UserID INT NOT NULL,
    RoleID INT NOT NULL,
    AssignedAt DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    AssignedBy INT NULL,

    CONSTRAINT PK_UserRoles
        PRIMARY KEY (UserID, RoleID),

    CONSTRAINT FK_UserRoles_Users
        FOREIGN KEY (UserID) REFERENCES sec.Users(UserID),

    CONSTRAINT FK_UserRoles_Roles
        FOREIGN KEY (RoleID) REFERENCES sec.Roles(RoleID),

    CONSTRAINT FK_UserRoles_AssignedBy
        FOREIGN KEY (AssignedBy) REFERENCES sec.Users(UserID)
);
GO

-- 4. Insertion des rôles initiaux
INSERT INTO sec.Roles (RoleCode, RoleName, Description)
VALUES
('ADMIN', 'Administrateur',
 'Accès aux commandes et à la gestion du système'),
('USER', 'Utilisateur standard',
 'Accès en consultation aux analyses');
GO
