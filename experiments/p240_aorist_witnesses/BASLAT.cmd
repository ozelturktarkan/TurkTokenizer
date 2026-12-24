@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P240_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P240: P239 + 3 yer duzeltmesi ve 2 dis doner tanigi, CPU A3 egitimi ve ayri A2 kalibrasyonu.
if not exist "%P240_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P240_PYTHON%" -B -u -X utf8 -m experiments.p240_aorist_witnesses.run %*
set "P240_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P240_EXIT%
echo Durum ve sonuc: experiments\p240_aorist_witnesses\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P240_EXIT%
