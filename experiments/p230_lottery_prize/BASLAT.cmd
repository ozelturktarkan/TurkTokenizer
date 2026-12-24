@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P230_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P230: Piyango cekilisinden odul kazanildigina bagi. Yeni A2, bir hedef ve dort kontrol. Yerel CPU.
if not exist "%P230_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P230_PYTHON%" -B -u -X utf8 -m experiments.p230_lottery_prize.run %*
set "P230_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P230_EXIT%
echo Durum ve sonuc: experiments\p230_lottery_prize\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P230_EXIT%
