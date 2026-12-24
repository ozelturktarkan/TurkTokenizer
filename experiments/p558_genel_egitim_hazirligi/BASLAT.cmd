@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P558_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P558_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P558 - A1, A3 ve A2 genel hazirlik - TRAIN - yalniz yerel CPU - egitim ve kalibrasyon yok.
"%P558_PYTHON%" -B -u -X utf8 -m experiments.p558_genel_egitim_hazirligi.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p558_genel_egitim_hazirligi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
