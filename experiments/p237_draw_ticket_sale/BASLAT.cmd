@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P237_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P237: Cekilis biletleri de sattilar. Yalin kok 140315, yeni A2, 12 arsiv kontrolu. Yerel CPU.
if not exist "%P237_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P237_PYTHON%" -B -u -X utf8 -m experiments.p237_draw_ticket_sale.run %*
set "P237_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P237_EXIT%
echo Durum ve sonuc: experiments\p237_draw_ticket_sale\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P237_EXIT%
