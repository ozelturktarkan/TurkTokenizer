@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P561_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P561_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
if not exist "%~dp0onay.json" (
  echo P561 onay kaydi eksik. Egitim baslamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P561 - A3 A ve B - 9/3 - 174247 + 576 - 10247 dogrulama - Yerel CPU - A2 yok.
"%P561_PYTHON%" -B -u -X utf8 -m experiments.p561_iki_a3_9_3.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p561_iki_a3_9_3\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
