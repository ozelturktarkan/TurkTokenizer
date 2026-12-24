@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P557_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P557_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P557 - TRAIN - 42 eylem adi - 22 ornek - 17 kazanim - 142 koruma - 515 panel - 489 koruma. Yerel CPU, egitim yok.
"%P557_PYTHON%" -B -u -X utf8 -m experiments.p557_eylem_adi_ve_yuklem.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p557_eylem_adi_ve_yuklem\status.json ve SONUC.md ve BAGLANTILAR.md
if "%~1"=="" pause
exit /b %CODE%
