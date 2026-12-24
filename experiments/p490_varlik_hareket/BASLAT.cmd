@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P490_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P490 - Varlik ve varmak - 7 adres ve ayri TRAIN. Yerel CPU.
if not exist "%P490_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P490_PYTHON%" -B -u -X utf8 -m experiments.p490_varlik_hareket.run
set "P490_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p490_varlik_hareket\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P490_EXIT%
