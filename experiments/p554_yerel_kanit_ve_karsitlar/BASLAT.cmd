@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P554_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P554_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P554 - 2 hedef - 9 karsit - 1 eksilti - 15 kazanim - 142 koruma - 515 panel - 489 koruma. Yerel CPU, egitim yok.
"%P554_PYTHON%" -B -u -X utf8 -m experiments.p554_yerel_kanit_ve_karsitlar.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p554_yerel_kanit_ve_karsitlar\status.json ve SONUC.md ve BAGLANTILAR.md
if "%~1"=="" pause
exit /b %CODE%
