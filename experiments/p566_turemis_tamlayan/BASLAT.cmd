@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P566_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P566_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P566 - P185 ve P565 - 32 + 720 eylem adi - 22021 koruma - 17 engel - 489 hedef - 28450 DEV ve P225.
echo Yerel CPU. Egitim, kalibrasyon ve esik aramasi yok.
"%P566_PYTHON%" -B -u -X utf8 -m experiments.p566_turemis_tamlayan.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p566_turemis_tamlayan\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
