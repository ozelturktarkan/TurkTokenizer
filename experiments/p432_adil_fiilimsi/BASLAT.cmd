@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P432_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P432 - adil sonrasi fiilimsi. Yerel CPU.
if not exist "%P432_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P432_PYTHON%" -B -u -X utf8 -m experiments.p432_adil_fiilimsi.run
set "P432_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p432_adil_fiilimsi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P432_EXIT%
