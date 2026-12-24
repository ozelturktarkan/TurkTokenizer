@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P502_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P502 - 18 dal ve 4 kosul - 27512 TRAIN cumlesi - egitim yok. Yerel CPU.
if not exist "%P502_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P502_PYTHON%" -B -u -X utf8 -m experiments.p502_ortak_isaret_maliyeti.run
set "P502_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p502_ortak_isaret_maliyeti\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P502_EXIT%
