@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P548_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P548_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P548 - P543 A - 20927 kayit - 403 inceleme - 515 panel - 489 koruma. Yerel CPU, egitim yok.
"%P548_PYTHON%" -B -u -X utf8 -m experiments.p548_dik_iki_yon.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p548_dik_iki_yon\status.json ve SONUC.md ve ETIKETLER.md
if "%~1"=="" pause
exit /b %CODE%
