@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P474_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P474 - Gonderge ve parca - 36 TRAIN, 10 kontrol. Yerel CPU.
if not exist "%P474_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P474_PYTHON%" -B -u -X utf8 -m experiments.p474_gonderge_ve_parca.run
set "P474_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p474_gonderge_ve_parca\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P474_EXIT%
