@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P186_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P186_PYTHON%" (
  echo P186 yerel Python ortami bulunamadi.
  exit /b 1
)
echo P186: A3 cogul sahip secimi, modele ozel A2, P185 kazanimi ve CALIB kontrolleri.
"%P186_PYTHON%" -B -u -X utf8 -m experiments.p186_plural_selector.run %*
set "P186_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P186_EXIT%
echo Durum ve sonuc: experiments\p186_plural_selector\status.json ve SONUC.md
if not defined P186_NO_PAUSE pause
exit /b %P186_EXIT%
