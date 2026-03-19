@echo off
:: ============================================================================
::  BUILD.BAT — Retro Games Pack v4.0.0 — Portable EXE Builder
::  Author  : Sebastian Januchowski
::  Company : polsoft.ITS(tm) Group
::  (c) 2026 All rights reserved.
::
::  Usage:
::    build.bat              — full clean build
::    build.bat --no-clean   — skip cleaning previous dist/build folders
::    build.bat --help       — show this help
::
::  Requirements:
::    - Python 3.9+ in PATH
::    - pip (bundled with Python)
::    - Internet access for first-time dependency download
::    - Windows 10/11 (64-bit recommended)
::
::  Output:
::    dist\RetroGamesPack.exe   — standalone portable executable
::                                (copy anywhere, no installer needed)
:: ============================================================================

setlocal EnableDelayedExpansion

:: ── Configuration ────────────────────────────────────────────────────────────
set "APP_NAME=Retro Games Pack"
set "APP_VERSION=4.0.0"
set "EXE_NAME=RetroGamesPack"
set "MAIN_SCRIPT=retro_games_standalone.py"
set "SPEC_FILE=RetroGamesPack.spec"
set "ICO_FILE=ico.ico"
set "VERSION_FILE=version_info.txt"
set "DIST_DIR=dist"
set "BUILD_DIR=build"
set "OUTPUT_EXE=%DIST_DIR%\%EXE_NAME%.exe"

:: Minimum Python version required
set "PYTHON_MIN_MAJOR=3"
set "PYTHON_MIN_MINOR=9"

:: ── Parse arguments ───────────────────────────────────────────────────────────
set "DO_CLEAN=1"
set "SHOW_HELP=0"

for %%A in (%*) do (
    if /I "%%A"=="--no-clean"  set "DO_CLEAN=0"
    if /I "%%A"=="--help"      set "SHOW_HELP=1"
    if /I "%%A"=="-h"          set "SHOW_HELP=1"
    if /I "%%A"=="/?"          set "SHOW_HELP=1"
)

if %SHOW_HELP%==1 (
    echo.
    echo  %APP_NAME% — Build Script
    echo  ----------------------------------------
    echo  Usage: build.bat [options]
    echo.
    echo  Options:
    echo    --no-clean    Skip removing previous dist/ and build/ directories
    echo    --help        Show this help message
    echo.
    echo  Output: %DIST_DIR%\%EXE_NAME%.exe
    echo.
    goto :EOF
)

:: ── Banner ───────────────────────────────────────────────────────────────────
echo.
echo  ============================================================
echo   %APP_NAME%  v%APP_VERSION%
echo   Portable EXE Builder — polsoft.ITS(tm) Group
echo  ============================================================
echo.

:: ── Step 1: Verify Python is available ───────────────────────────────────────
echo  [1/7] Checking Python installation...

where python >nul 2>&1
if errorlevel 1 (
    echo.
    echo  [ERROR] Python not found in PATH.
    echo          Download from: https://www.python.org/downloads/
    echo          Make sure to check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

:: Check Python version
for /f "tokens=2 delims= " %%V in ('python --version 2^>^&1') do set "PY_VER=%%V"
for /f "tokens=1,2 delims=." %%A in ("!PY_VER!") do (
    set "PY_MAJOR=%%A"
    set "PY_MINOR=%%B"
)

echo       Found Python !PY_VER!

if !PY_MAJOR! LSS %PYTHON_MIN_MAJOR% (
    echo  [ERROR] Python %PYTHON_MIN_MAJOR%.%PYTHON_MIN_MINOR%+ is required. Found !PY_VER!
    pause & exit /b 1
)
if !PY_MAJOR! EQU %PYTHON_MIN_MAJOR% if !PY_MINOR! LSS %PYTHON_MIN_MINOR% (
    echo  [ERROR] Python %PYTHON_MIN_MAJOR%.%PYTHON_MIN_MINOR%+ is required. Found !PY_VER!
    pause & exit /b 1
)
echo       OK — Python !PY_VER! meets requirements ^(%PYTHON_MIN_MAJOR%.%PYTHON_MIN_MINOR%+^)

:: ── Step 2: Check required source files ──────────────────────────────────────
echo.
echo  [2/7] Checking source files...

set "MISSING_FILES=0"
for %%F in ("%MAIN_SCRIPT%" "%SPEC_FILE%" "%VERSION_FILE%" "%ICO_FILE%") do (
    if not exist %%F (
        echo  [ERROR] Missing file: %%F
        set "MISSING_FILES=1"
    ) else (
        echo       Found: %%~F
    )
)

if %MISSING_FILES%==1 (
    echo.
    echo  [ERROR] One or more required files are missing.
    echo          Make sure all build files are in the same directory as this script.
    pause & exit /b 1
)

:: ── Step 3: Install / upgrade dependencies ───────────────────────────────────
echo.
echo  [3/7] Installing/upgrading dependencies...

echo       Upgrading pip...
python -m pip install --upgrade pip --quiet
if errorlevel 1 (
    echo  [WARNING] pip upgrade failed — continuing with current version.
)

echo       Installing PyQt6...
python -m pip install PyQt6 --quiet --upgrade
if errorlevel 1 (
    echo  [ERROR] Failed to install PyQt6.
    echo          Check your internet connection and try again.
    pause & exit /b 1
)
echo       PyQt6 OK

echo       Installing PyInstaller...
python -m pip install pyinstaller --quiet --upgrade
if errorlevel 1 (
    echo  [ERROR] Failed to install PyInstaller.
    pause & exit /b 1
)
for /f "tokens=*" %%V in ('python -m PyInstaller --version 2^>^&1') do set "PI_VER=%%V"
echo       PyInstaller !PI_VER! OK

:: Check for UPX (optional — compresses the exe)
echo       Checking for UPX (optional compressor)...
where upx >nul 2>&1
if errorlevel 1 (
    echo       UPX not found — build will proceed without compression.
    echo       To enable UPX: download from https://upx.github.io/ and add to PATH.
) else (
    for /f "tokens=*" %%V in ('upx --version 2^>^&1 ^| findstr /i "upx"') do echo       %%V
)

:: ── Step 4: Clean previous build artifacts ───────────────────────────────────
echo.
echo  [4/7] Cleaning previous build artifacts...

if %DO_CLEAN%==1 (
    if exist "%BUILD_DIR%\" (
        echo       Removing build\...
        rd /s /q "%BUILD_DIR%"
    )
    if exist "%DIST_DIR%\" (
        echo       Removing dist\...
        rd /s /q "%DIST_DIR%"
    )
    :: Remove PyInstaller cache
    if exist "__pycache__\" rd /s /q "__pycache__"
    if exist "*.pyc"        del /q *.pyc
    echo       Clean complete.
) else (
    echo       Skipped ^(--no-clean^).
)

:: ── Step 5: Run PyInstaller ───────────────────────────────────────────────────
echo.
echo  [5/7] Building portable EXE with PyInstaller...
echo        Spec file : %SPEC_FILE%
echo        Icon      : %ICO_FILE%
echo        Version   : %VERSION_FILE%
echo.

python -m PyInstaller ^
    --clean ^
    --noconfirm ^
    --log-level WARN ^
    "%SPEC_FILE%"

if errorlevel 1 (
    echo.
    echo  [ERROR] PyInstaller build FAILED.
    echo          Check the output above for details.
    echo          Common issues:
    echo            - Missing PyQt6 plugins: run  pip install PyQt6-Qt6 PyQt6-sip
    echo            - Antivirus blocking build: temporarily disable real-time protection
    echo            - UPX error: install UPX or set upx=False in the .spec file
    echo.
    pause & exit /b 1
)

:: ── Step 6: Verify output ─────────────────────────────────────────────────────
echo.
echo  [6/7] Verifying output...

if not exist "%OUTPUT_EXE%" (
    echo  [ERROR] Expected output not found: %OUTPUT_EXE%
    pause & exit /b 1
)

:: Get file size in MB
for %%F in ("%OUTPUT_EXE%") do set "EXE_BYTES=%%~zF"
set /a "EXE_MB=!EXE_BYTES! / 1048576"
set /a "EXE_KB=(!EXE_BYTES! - !EXE_MB! * 1048576) / 1024"

echo       Output   : %OUTPUT_EXE%
echo       Size     : !EXE_MB! MB (!EXE_BYTES! bytes)

:: Quick sanity check — make sure the exe is at least 10 MB
:: (a proper PyQt6 bundle should be much larger than a corrupted/empty file)
if !EXE_BYTES! LSS 10485760 (
    echo  [WARNING] EXE is smaller than expected ^(^<10 MB^).
    echo            The build may be incomplete. Check PyInstaller output.
)

:: ── Step 7: Copy plugin files next to the EXE ────────────────────────────────
echo.
echo  [7/7] Copying plugin files to dist\...

set "PLUGIN_COUNT=0"
for %%F in ("*_plugin.py" "*_plugin.exe") do (
    if exist "%%F" (
        copy /y "%%F" "%DIST_DIR%\" >nul
        echo       Copied plugin: %%~nxF
        set /a "PLUGIN_COUNT+=1"
    )
)
if %PLUGIN_COUNT%==0 (
    echo       No plugin files found ^(*.py / *.exe^) — skipped.
) else (
    echo       !PLUGIN_COUNT! plugin file(s) copied.
)

:: Copy the icon next to the exe (optional — for Windows shortcut)
if exist "%ICO_FILE%" (
    copy /y "%ICO_FILE%" "%DIST_DIR%\" >nul
    echo       Copied icon: %ICO_FILE%
)

:: ── Summary ───────────────────────────────────────────────────────────────────
echo.
echo  ============================================================
echo   BUILD SUCCESSFUL
echo  ============================================================
echo.
echo   Application : %APP_NAME% v%APP_VERSION%
echo   Executable  : %OUTPUT_EXE%
echo   Size        : !EXE_MB! MB
echo.
echo   The EXE is fully portable — copy the entire dist\ folder
echo   to any Windows machine. No installation required.
echo.
echo   Plugin files ^(*_plugin.py / *_plugin.exe^) must be placed
echo   in the same directory as RetroGamesPack.exe to be loaded.
echo.

:: Ask user whether to launch the exe immediately
set /p "RUN_NOW=  Launch RetroGamesPack.exe now? [Y/N]: "
if /I "%RUN_NOW%"=="Y" (
    echo.
    echo   Starting %EXE_NAME%.exe...
    start "" "%OUTPUT_EXE%"
)

echo.
echo   Done. Press any key to exit.
pause >nul
endlocal
