@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P552_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P552_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P552 - 18 + 3 takdirde - yuklem ve tur - 142 koruma - 515 panel - 489 koruma. Yerel CPU, egitim yok.
"%P552_PYTHON%" -B -u -X utf8 -m experiments.p552_takdirde_bag_ve_tur.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p552_takdirde_bag_ve_tur\status.json ve SONUC.md ve BAGLANTILAR.md
if "%~1"=="" pause
exit /b %CODE%
