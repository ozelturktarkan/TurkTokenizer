@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P239_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P239: 5 TRAIN etiketi, sabit adaylar, CPU A3 egitimi ve ayri A2 kalibrasyonu.
if not exist "%P239_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P239_PYTHON%" -B -u -X utf8 -m experiments.p239_aorist_labels.run %*
set "P239_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P239_EXIT%
echo Durum ve sonuc: experiments\p239_aorist_labels\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P239_EXIT%
