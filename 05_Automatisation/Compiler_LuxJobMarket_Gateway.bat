@echo off
setlocal
title LuxJobMarket - Compilation de la passerelle

REM Dossier du projet = dossier parent de 05_Automatisation
set "AUTOMATION_DIR=%~dp0"
set "PROJECT_DIR=%~dp0.."
set "PYTHON_EXE=%PROJECT_DIR%\.venv\Scripts\python.exe"

echo ============================================================
echo   LuxJobMarket - Compilation de la passerelle Windows
echo ============================================================
echo.

if not exist "%AUTOMATION_DIR%local_gateway.py" (
    echo [ERREUR] local_gateway.py est introuvable.
    pause
    exit /b 1
)

if not exist "%PYTHON_EXE%" (
    echo [ERREUR] Environnement Python du projet introuvable :
    echo %PYTHON_EXE%
    echo.
    echo Creez d'abord .venv et installez PyInstaller.
    pause
    exit /b 1
)

echo [1/3] Verification de PyInstaller...
"%PYTHON_EXE%" -m PyInstaller --version >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] PyInstaller n'est pas installe.
    echo Installez-le avec : .venv\Scripts\python.exe -m pip install pyinstaller
    pause
    exit /b 1
)

echo.
echo [2/3] Compilation de local_gateway.py...
"%PYTHON_EXE%" -m PyInstaller --noconfirm --clean --onefile --console --name LuxJobMarket_Gateway --distpath "%AUTOMATION_DIR%dist" --workpath "%AUTOMATION_DIR%build" --specpath "%AUTOMATION_DIR%build" "%AUTOMATION_DIR%local_gateway.py"
if errorlevel 1 (
    echo.
    echo [ERREUR] La compilation a echoue.
    pause
    exit /b 1
)

echo.
echo [3/3] Verification du fichier genere...
if not exist "%AUTOMATION_DIR%dist\LuxJobMarket_Gateway.exe" (
    echo [ERREUR] Le fichier EXE attendu n'a pas ete genere.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo   COMPILATION TERMINEE
echo ============================================================
echo Fichier genere :
echo %AUTOMATION_DIR%dist\LuxJobMarket_Gateway.exe
echo.
echo IMPORTANT :
echo - Les parametres requis doivent etre definis dans Windows.
echo - Power Automate Desktop doit toujours etre installe.
echo - Le fichier EXE sera publie via GitHub Releases.
echo.
pause
endlocal
