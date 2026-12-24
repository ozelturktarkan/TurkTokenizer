@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P241_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P241: P240 sabit A3 ve sag olumsuz fiil kabuluyle A2. Yerel CPU, 3 hedef ve 44 kayit.
if not exist "%P241_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P241_PYTHON%" -B -u -X utf8 -m experiments.p241_right_aorist.run %*
set "P241_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P241_EXIT%
echo Durum ve sonuc: experiments\p241_right_aorist\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P241_EXIT%
