@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P493_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P493 - Ortak karar - 389 soru ve 60 varlik adresi - TRAIN. Yerel CPU.
if not exist "%P493_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P493_PYTHON%" -B -u -X utf8 -m experiments.p493_ortak_karar.run
set "P493_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p493_ortak_karar\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P493_EXIT%
