@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P227_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P227: Odul ve kazanan bagi, P185 tabani, modele ozel A2 ve yedi TRAIN konumu. Yerel CPU.
if not exist "%P227_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P227_PYTHON%" -B -u -X utf8 -m experiments.p227_draw_witness.run %*
set "P227_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P227_EXIT%
echo Durum ve sonuc: experiments\p227_draw_witness\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P227_EXIT%
