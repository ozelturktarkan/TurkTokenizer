@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "P190_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P190_PYTHON%" (
  echo P190 yerel Python ortami bulunamadi.
  exit /b 1
)
echo P190: P185 yalin ozel ad retleri. Yerel CPU, ayri CALIB ve tum DEV.
"%P190_PYTHON%" -B -u -X utf8 -m experiments.p190_bare_names.run %*
set "P190_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P190_EXIT%
echo Durum ve sonuc: experiments\p190_bare_names\status.json ve SONUC.md
if not defined P190_NO_PAUSE pause
exit /b %P190_EXIT%
