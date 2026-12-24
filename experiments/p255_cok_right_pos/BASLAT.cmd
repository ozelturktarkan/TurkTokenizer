@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P255_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P255: cok zarfi, sag komsu A3 onerileri, TRAIN, CALIB ve DEV. Yerel CPU.
if not exist "%P255_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P255_PYTHON%" -B -u -X utf8 -m experiments.p255_cok_right_pos.run %*
set "P255_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P255_EXIT%
echo Durum ve sonuc: experiments\p255_cok_right_pos\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P255_EXIT%
