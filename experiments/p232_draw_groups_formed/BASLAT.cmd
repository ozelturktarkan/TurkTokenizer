@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P232_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P232: Cekilisten sonra gruplar olustu. Yeni A2, bir hedef ve alti kontrol. Yerel CPU.
if not exist "%P232_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P232_PYTHON%" -B -u -X utf8 -m experiments.p232_draw_groups_formed.run %*
set "P232_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P232_EXIT%
echo Durum ve sonuc: experiments\p232_draw_groups_formed\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P232_EXIT%
