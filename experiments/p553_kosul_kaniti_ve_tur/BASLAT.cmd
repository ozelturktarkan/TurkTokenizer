@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P553_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P553_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P553 - 21 takdirde - 3 yuklem - 13 tur - 18 ilk - 142 koruma - 515 panel - 489 koruma. Yerel CPU, egitim yok.
"%P553_PYTHON%" -B -u -X utf8 -m experiments.p553_kosul_kaniti_ve_tur.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p553_kosul_kaniti_ve_tur\status.json ve SONUC.md ve BAGLANTILAR.md
if "%~1"=="" pause
exit /b %CODE%
