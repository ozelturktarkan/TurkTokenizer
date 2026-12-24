@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P184_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P184_PYTHON%" (
  echo P184 yerel Python ortami bulunamadi.
  exit /b 1
)
echo P184: P181D sabit A3, tamlama kanitli A2. 118 hedef, 53 supheli yol ve tum DEV.
"%P184_PYTHON%" -B -u -X utf8 -m experiments.p184_compound_gate.run %*
set "P184_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P184_EXIT%
echo Durum ve sonuc: experiments\p184_compound_gate\status.json ve SONUC.md
if not defined P184_NO_PAUSE pause
exit /b %P184_EXIT%
