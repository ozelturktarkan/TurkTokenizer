@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P449_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P449 - Ikileme ve yargi. K11.1 ve K11.2. 40 TRAIN, 4 CALIB, 6 gelir, 14 tasarim. Yerel CPU.
if not exist "%P449_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P449_PYTHON%" -B -u -X utf8 -m experiments.p449_ikileme_yargi.run
set "P449_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p449_ikileme_yargi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P449_EXIT%
