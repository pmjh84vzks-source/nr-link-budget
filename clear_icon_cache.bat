@echo off
echo ==========================================
echo  Clearing Windows Icon Cache
echo ==========================================
echo.
echo This will restart Explorer. Desktop will flash.
echo.
pause

taskkill /f /im explorer.exe >nul 2>&1
timeout /t 1 >nul

cd /d %userprofile%\AppData\Local
del /a /q IconCache.db >nul 2>&1

cd /d %userprofile%\AppData\Local\Microsoft\Windows\Explorer
del /a /q thumbcache_*.db >nul 2>&1

start explorer.exe

echo.
echo ==========================================
echo  Icon cache cleared! 
echo ==========================================
echo.
pause
