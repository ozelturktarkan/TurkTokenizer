@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "P197_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P197_PYTHON%" (
  echo P197 yerel Python ortami bulunamadi.
  exit /b 1
)
echo P197: Rakip kokler, ozel ad korumasi, normal P185 ek ID'leri ve yeni A2. P185 ile tam DEV. Yerel CPU.
"%P197_PYTHON%" -B -u -X utf8 -m experiments.p197_rival_roots.run %*
set "P197_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P197_EXIT%
echo Durum ve sonuc: experiments\p197_rival_roots\status.json ve SONUC.md
if not defined P197_NO_PAUSE pause
exit /b %P197_EXIT%
