@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P172_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if exist "%P172_PYTHON%" goto run
echo Yerel Python bulunamadi: "%P172_PYTHON%"
set "P172_EXIT=1"
goto finish
:run
echo P172: P171, yalniz cerceve, yalniz baglac ve iki kosul birlikte.
"%P172_PYTHON%" -B -u experiments\p172_talep\run.py %*
set "P172_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" goto finish
echo Rapor: experiments\p172_talep\SONUC.md
echo Durum: experiments\p172_talep\status.json
:finish
if not defined P172_NO_PAUSE pause
exit /b %P172_EXIT%
