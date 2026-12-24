@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P248_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P248: Geri vokal + yap. Alternatif isim adayi, 6 hedef, 39 kontrol. A3 ve yeni A2. Yerel CPU.
if not exist "%P248_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P248_PYTHON%" -B -u -X utf8 -m experiments.p248_vocal_candidate.run %*
set "P248_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P248_EXIT%
echo Durum ve sonuc: experiments\p248_vocal_candidate\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P248_EXIT%
