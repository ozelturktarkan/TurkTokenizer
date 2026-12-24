@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P238_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P238: Cekilis bileti, iki belge ve capraz A2 tanigi. Sabit A3 ve esik. Yerel CPU.
if not exist "%P238_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P238_PYTHON%" -B -u -X utf8 -m experiments.p238_draw_ticket_witness.run %*
set "P238_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P238_EXIT%
echo Durum ve sonuc: experiments\p238_draw_ticket_witness\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P238_EXIT%
