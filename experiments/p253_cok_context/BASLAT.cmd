@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P253_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P253: cok zarfi, komsu turleri, TRAIN ve CALIB belge destegi, DEV karsilastirmasi. Yerel CPU.
if not exist "%P253_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P253_PYTHON%" -B -u -X utf8 -m experiments.p253_cok_context.run %*
set "P253_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P253_EXIT%
echo Durum ve sonuc: experiments\p253_cok_context\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P253_EXIT%
