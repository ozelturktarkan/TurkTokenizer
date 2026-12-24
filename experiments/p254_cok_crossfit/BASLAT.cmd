@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P254_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P254: 5 TRAIN grubu, 72 ortak ve 82 ayri CALIB kaydi, DEV karsilastirmasi. Yerel CPU.
if not exist "%P254_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P254_PYTHON%" -B -u -X utf8 -m experiments.p254_cok_crossfit.run %*
set "P254_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P254_EXIT%
echo Durum ve sonuc: experiments\p254_cok_crossfit\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P254_EXIT%
