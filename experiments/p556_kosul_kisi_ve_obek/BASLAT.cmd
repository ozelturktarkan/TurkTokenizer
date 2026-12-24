@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P556_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P556_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P556 - TRAIN - 3 kosul - 22 ornek - 17 kazanim - 142 koruma - 515 panel - 489 koruma. Yerel CPU, egitim yok.
"%P556_PYTHON%" -B -u -X utf8 -m experiments.p556_kosul_kisi_ve_obek.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p556_kosul_kisi_ve_obek\status.json ve SONUC.md ve BAGLANTILAR.md
if "%~1"=="" pause
exit /b %CODE%
