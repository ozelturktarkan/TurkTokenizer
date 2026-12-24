@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P226_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P226: 3 TRAIN etiketi, sabit adaylar, CPU A3 egitimi ve ayri A2 kalibrasyonu.
if not exist "%P226_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P226_PYTHON%" -B -u -X utf8 -m experiments.p226_campaign_labels.run %*
set "P226_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P226_EXIT%
echo Durum ve sonuc: experiments\p226_campaign_labels\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P226_EXIT%
