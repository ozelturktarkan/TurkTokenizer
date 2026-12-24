@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P249_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P249: Geri vokal + yap. Vokal isim yolu, 16 hedef, 43 kontrol. A3 ve yeni A2. Yerel CPU.
if not exist "%P249_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P249_PYTHON%" -B -u -X utf8 -m experiments.p249_vocal_noun.run %*
set "P249_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P249_EXIT%
echo Durum ve sonuc: experiments\p249_vocal_noun\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P249_EXIT%
