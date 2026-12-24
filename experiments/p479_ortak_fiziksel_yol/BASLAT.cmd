@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P479_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P479 - Ortak fiziksel yol - 24 cift, 29 kontrol, 389 soru TRAIN. Yerel CPU.
if not exist "%P479_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P479_PYTHON%" -B -u -X utf8 -m experiments.p479_ortak_fiziksel_yol.run
set "P479_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p479_ortak_fiziksel_yol\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P479_EXIT%
