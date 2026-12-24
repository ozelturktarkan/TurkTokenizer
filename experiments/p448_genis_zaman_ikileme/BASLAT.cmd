@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P448_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P448 - Genis zaman ikilemeleri. K11.1 ve K11.2. 40 TRAIN, 4 CALIB, 6 ayri kontrol. Yerel CPU.
if not exist "%P448_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P448_PYTHON%" -B -u -X utf8 -m experiments.p448_genis_zaman_ikileme.run
set "P448_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p448_genis_zaman_ikileme\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P448_EXIT%
