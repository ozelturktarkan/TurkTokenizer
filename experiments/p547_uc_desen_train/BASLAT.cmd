@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P547_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P547_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P547 - 3 desen - 295907 TRAIN - 515 panel - 489 koruma. Yerel CPU, egitim yok.
"%P547_PYTHON%" -B -u -X utf8 -m experiments.p547_uc_desen_train.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p547_uc_desen_train\status.json ve SONUC.md ve UC-ORNEK.md
if "%~1"=="" pause
exit /b %CODE%
