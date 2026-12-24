@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P173_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if exist "%P173_PYTHON%" goto run
echo Yerel Python bulunamadi: "%P173_PYTHON%"
set "P173_EXIT=1"
goto finish
:run
echo P173: iki kamyonu hedefi, Veda turlari ve diger kontroller. Yerel CPU.
"%P173_PYTHON%" -B -u experiments\p173_vehicle_object\run.py %*
set "P173_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" goto finish
echo Rapor: experiments\p173_vehicle_object\SONUC.md
echo Durum: experiments\p173_vehicle_object\status.json
:finish
if not defined P173_NO_PAUSE pause
exit /b %P173_EXIT%
