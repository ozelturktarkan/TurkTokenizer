@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P563_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P563_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P563 - P185, A3-A2 A ve B - 23478 DEV - 4972 P225 web - 515 panel - 489 kontrol.
echo Yerel CPU. Egitim, kalibrasyon ve esik aramasi yok.
"%P563_PYTHON%" -B -u -X utf8 -m experiments.p563_uc_sistem_dev_web.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p563_uc_sistem_dev_web\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
