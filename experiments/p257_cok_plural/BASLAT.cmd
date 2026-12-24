@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P257_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P257: cok ve cogul adlar. Yalniz TRAIN. Yerel CPU.
if not exist "%P257_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P257_PYTHON%" -B -u -X utf8 -m experiments.p257_cok_plural.run %*
set "P257_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P257_EXIT%
echo Durum ve sonuc: experiments\p257_cok_plural\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P257_EXIT%
