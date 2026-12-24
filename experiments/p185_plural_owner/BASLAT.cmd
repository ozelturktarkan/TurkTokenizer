@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P185_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P185_PYTHON%" (
  echo P185 yerel Python ortami bulunamadi.
  exit /b 1
)
echo P185: Cogul tamlayan ve tekil iyelik vetosu. Dort P184 acilisi ve CALIB kontrolleri.
"%P185_PYTHON%" -B -u -X utf8 -m experiments.p185_plural_owner.run %*
set "P185_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P185_EXIT%
echo Durum ve sonuc: experiments\p185_plural_owner\status.json ve SONUC.md
if not defined P185_NO_PAUSE pause
exit /b %P185_EXIT%
