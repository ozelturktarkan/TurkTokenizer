@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P229_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P229: Nebraska parasal odul bagi. Yeni A2, Mimey, Kabardiya ve kutuphane kontrolleri. Yerel CPU.
if not exist "%P229_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P229_PYTHON%" -B -u -X utf8 -m experiments.p229_draw_amount.run %*
set "P229_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P229_EXIT%
echo Durum ve sonuc: experiments\p229_draw_amount\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P229_EXIT%
