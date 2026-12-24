@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P562_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P562_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
if not exist "%~dp0onay.json" (
  echo P562 onay kaydi eksik. Kalibrasyon baslamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P562 - A2-A ve A2-B - 5 kat - 6165 uyarlama - 7024 esik - 4989 ic degerlendirme.
echo Yerel CPU. P561 A3 sabit. Yeni A3 egitimi yok.
"%P562_PYTHON%" -B -u -X utf8 -m experiments.p562_iki_a2_kalibrasyon.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p562_iki_a2_kalibrasyon\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
