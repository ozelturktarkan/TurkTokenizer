@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P571_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P571_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P571 - P185 + P568 - 2497 cumle - 22021 koruma - 27 engel - 489 hedef - 28450 DEV ve P225.
echo Yerel CPU. Ham metinden ortak motor. Egitim, kalibrasyon ve esik aramasi yok.
"%P571_PYTHON%" -B -u -X utf8 -m experiments.p571_ortak_motor.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p571_ortak_motor\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
