@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P228_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P228: Cekilisten para kazanmak. Mimey, modele ozel A2, Kabardiya ve kutuphane. Yerel CPU.
if not exist "%P228_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P228_PYTHON%" -B -u -X utf8 -m experiments.p228_draw_money.run %*
set "P228_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P228_EXIT%
echo Durum ve sonuc: experiments\p228_draw_money\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P228_EXIT%
