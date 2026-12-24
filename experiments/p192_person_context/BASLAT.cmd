@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "P192_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P192_PYTHON%" (
  echo P192 yerel Python ortami bulunamadi.
  exit /b 1
)
echo P192: Unvan/eylem bagi ve yeni A2. 10 kontrol, 14 TRAIN baglami, ayri belgeler ve tum DEV. Yerel CPU.
"%P192_PYTHON%" -B -u -X utf8 -m experiments.p192_person_context.run %*
set "P192_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P192_EXIT%
echo Durum ve sonuc: experiments\p192_person_context\status.json ve SONUC.md
if not defined P192_NO_PAUSE pause
exit /b %P192_EXIT%
