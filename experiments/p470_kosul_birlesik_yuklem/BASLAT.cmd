@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P470_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P470 - Kosul ve birlesik yuklem - 44 hedef, 6 kontrol. Yerel CPU.
if not exist "%P470_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P470_PYTHON%" -B -u -X utf8 -m experiments.p470_kosul_birlesik_yuklem.run
set "P470_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p470_kosul_birlesik_yuklem\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P470_EXIT%
