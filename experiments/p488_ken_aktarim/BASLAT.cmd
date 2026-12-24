@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P488_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P488 - Sag obek ve alinti - 3 erteleme, 195 koruma TRAIN. Yerel CPU.
if not exist "%P488_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P488_PYTHON%" -B -u -X utf8 -m experiments.p488_ken_aktarim.run
set "P488_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p488_ken_aktarim\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P488_EXIT%
