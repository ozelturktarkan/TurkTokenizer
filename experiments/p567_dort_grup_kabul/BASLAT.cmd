@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P567_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P567_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P567 - P185 ve P566 - 398 uyusmazlik - 4 grup - 22021 koruma - 17 engel - 489 hedef - 28450 DEV ve P225.
echo Yerel CPU. Egitim, kalibrasyon ve esik aramasi yok.
"%P567_PYTHON%" -B -u -X utf8 -m experiments.p567_dort_grup_kabul.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p567_dort_grup_kabul\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
