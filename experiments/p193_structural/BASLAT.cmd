@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "P193_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P193_PYTHON%" (
  echo P193 yerel Python ortami bulunamadi.
  exit /b 1
)
echo P193: Ozel adlar haric genel A2 ve baglamsal A3+A2. P185 ile tam DEV. Yerel CPU.
"%P193_PYTHON%" -B -u -X utf8 -m experiments.p193_structural.run %*
set "P193_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P193_EXIT%
echo Durum ve sonuc: experiments\p193_structural\status.json ve SONUC.md
if not defined P193_NO_PAUSE pause
exit /b %P193_EXIT%
