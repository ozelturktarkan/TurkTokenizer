@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P546_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P546_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P546 - Ortak baglam - 16 + 15 + 484 konum. Yerel CPU, egitim yok.
"%P546_PYTHON%" -B -u -X utf8 -m experiments.p546_ortak_baglam.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p546_ortak_baglam\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
