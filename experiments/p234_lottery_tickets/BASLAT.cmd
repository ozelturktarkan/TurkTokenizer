@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P234_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P234: Biletlerin taranmasi ve ayni cekiliste ikramiye. Yeni A2, bir hedef, dokuz kontrol. Yerel CPU.
if not exist "%P234_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P234_PYTHON%" -B -u -X utf8 -m experiments.p234_lottery_tickets.run %*
set "P234_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P234_EXIT%
echo Durum ve sonuc: experiments\p234_lottery_tickets\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P234_EXIT%
