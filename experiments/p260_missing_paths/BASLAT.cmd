@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P260_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P260: 767 eksik kaynak yolu. P21 sozlugu ve tum A1 adaylari. Yerel CPU.
if not exist "%P260_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P260_PYTHON%" -B -u -X utf8 -m experiments.p260_missing_paths.run %*
set "P260_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P260_EXIT%
echo Durum ve sonuc: experiments\p260_missing_paths\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P260_EXIT%
