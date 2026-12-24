@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
python -B -X utf8 "%~dp0canli.py" --canli
set "TEST_EXIT=%ERRORLEVEL%"
echo.
pause
exit /b %TEST_EXIT%
