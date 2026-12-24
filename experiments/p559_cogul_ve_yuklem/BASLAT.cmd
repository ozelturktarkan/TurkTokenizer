@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P559_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P559_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P558 rapor kurtarma + P559 - 3 cogul, 2 yuklem, 22/17/142/489 koruma - egitim yok.
"%P559_PYTHON%" -B -u -X utf8 -m experiments.p559_cogul_ve_yuklem.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p559_cogul_ve_yuklem\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
