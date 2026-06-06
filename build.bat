@echo off
chcp 65001 >nul
echo ==========================================
echo  5G NR Link Budget Calculator - Builder
echo ==========================================
echo.

REM Check if paimon.png exists
if not exist "assets\paimon.png" (
    echo ERROR: assets\paimon.png not found!
    echo Please place your cropped Paimon image at:
    echo   %CD%\assets\paimon.png
    pause
    exit /b 1
)

echo Found assets\paimon.png - OK
echo.

REM Clean ALL old build artifacts (must delete old exe too!)
if exist "NR_LinkBudget.spec" del /q "NR_LinkBudget.spec"
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"

echo Starting PyInstaller build...
echo This may take 2-5 minutes, please wait...
echo.

python -m PyInstaller nr_link_budget.py ^
  --name=NR_LinkBudget ^
  --onefile ^
  --windowed ^
  --icon="assets\icon.ico" ^
  --add-data "assets;assets" ^
  --hidden-import=PIL._tkinter_finder ^
  --hidden-import=matplotlib.backends.backend_tkagg ^
  --clean

if errorlevel 1 (
    echo.
    echo BUILD FAILED!
    pause
    exit /b 1
)

echo.
echo ==========================================
echo  BUILD SUCCESS!
echo ==========================================
echo.
echo Output file:
echo   %CD%\dist\NR_LinkBudget.exe
echo.
echo You can now copy this file and send to colleagues.
echo File size is typically 60-120MB (includes Python + all libraries).
echo.
pause
