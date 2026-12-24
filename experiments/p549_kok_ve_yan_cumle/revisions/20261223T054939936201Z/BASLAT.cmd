@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P549_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P549_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P549 - 27 konum - 4 grup - 20 karsit - 146 kontrol - 515 panel - 489 koruma. Yerel CPU, egitim yok.
"%P549_PYTHON%" -B -u -X utf8 -m experiments.p549_kok_ve_yan_cumle.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p549_kok_ve_yan_cumle\status.json ve SONUC.md ve ETIKETLER.md
if "%~1"=="" pause
exit /b %CODE%
