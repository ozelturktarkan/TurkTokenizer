@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P236_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P236: Cekilis biletini. Yalin kok 140315, yeni A2, 11 arsiv kontrolu. Yerel CPU.
if not exist "%P236_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P236_PYTHON%" -B -u -X utf8 -m experiments.p236_draw_ticket.run %*
set "P236_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P236_EXIT%
echo Durum ve sonuc: experiments\p236_draw_ticket\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P236_EXIT%
