@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P545_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P545_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P545 - P185 kabul denetimi. 24 DEV ve 7 web uyusmazligi, 388 ve 96 koruma. Yerel CPU, egitim yok.
"%P545_PYTHON%" -B -u -X utf8 -m experiments.p545_p185_kabul_denetimi.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p545_p185_kabul_denetimi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
