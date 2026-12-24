@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "P194_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P194_PYTHON%" (
  echo P194 yerel Python ortami bulunamadi.
  exit /b 1
)
echo P194: Rakip kok tanisi. Yerel Kalbur, ayri TRAIN belgeleri ve P193 arsivi. CPU.
"%P194_PYTHON%" -B -u -X utf8 -m experiments.p194_root_audit.run %*
set "P194_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P194_EXIT%
echo Durum ve sonuc: experiments\p194_root_audit\status.json ve SONUC.md
if not defined P194_NO_PAUSE pause
exit /b %P194_EXIT%
