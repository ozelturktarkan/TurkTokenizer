@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P235_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P235: Kura (cekilis) ile. Yalin kok 140315, yeni A2, on arsiv kontrolu. Yerel CPU.
if not exist "%P235_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P235_PYTHON%" -B -u -X utf8 -m experiments.p235_parenthetical_draw.run %*
set "P235_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P235_EXIT%
echo Durum ve sonuc: experiments\p235_parenthetical_draw\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P235_EXIT%
