@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P486_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P486 - Yakin bag - 46 erteleme, 122 kontrol TRAIN. Yerel CPU.
if not exist "%P486_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P486_PYTHON%" -B -u -X utf8 -m experiments.p486_yakin_bag.run
set "P486_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p486_yakin_bag\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P486_EXIT%
