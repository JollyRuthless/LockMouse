@echo off
title MouseLocker - EXE Builder

cd /d "%~dp0"

echo ============================================
echo  MouseLocker EXE Builder
echo ============================================
echo.
echo Working directory: %cd%
echo.

:: Search for Python in common locations
set PYTHON=

for %%p in (
    "C:\Program Files\Python312\python.exe"
    "C:\Program Files\Python311\python.exe"
    "C:\Program Files\Python310\python.exe"
    "C:\Program Files\Python39\python.exe"
    "C:\Program Files (x86)\Python312\python.exe"
    "C:\Program Files (x86)\Python311\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python39\python.exe"
) do (
    if exist %%p (
        set PYTHON=%%p
        goto :found
    )
)

:: Last resort - try py launcher
where py >nul 2>&1
if not errorlevel 1 (
    set PYTHON=py
    goto :found
)

echo ERROR: Could not find Python automatically.
echo Please open this bat file in Notepad and set the PYTHON path manually.
echo Run "where python" in a terminal to find your Python location.
pause
exit /b 1

:found
echo Found Python at: %PYTHON%
echo.

:: Check the script file exists
if not exist "mouse_locker.py" (
    echo ERROR: mouse_locker.py not found in %cd%
    echo Make sure mouse_locker.py and build_exe.bat are in the same folder.
    pause
    exit /b 1
)

echo [1/3] Installing dependencies...
%PYTHON% -m pip install pywin32 pynput pystray pillow pyinstaller --quiet

echo [2/3] Building EXE (this may take a minute)...
%PYTHON% -m PyInstaller ^
    --onefile ^
    --windowed ^
    --uac-admin ^
    --name "MouseLocker" ^
    --icon "ScreenLock_Icon.png" ^
    --add-data "ScreenLock_Icon.png;." ^
    --clean ^
    mouse_locker.py

if errorlevel 1 (
    echo.
    echo ERROR: Build failed. See output above for details.
    pause
    exit /b 1
)

echo.
echo [3/3] Done!
echo.
echo ============================================
echo  dist\MouseLocker.exe is ready!
echo ============================================
echo.
echo Copy dist\MouseLocker.exe to any Windows PC and run it.
echo No Python or extra installs needed on the target machine.
echo.
pause
