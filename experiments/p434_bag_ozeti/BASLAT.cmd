@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P434_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P434 - TRAIN baglarinda kanit denetimi. Yerel CPU.
if not exist "%P434_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P434_PYTHON%" -B -u -X utf8 -m experiments.p434_bag_ozeti.run
set "P434_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p434_bag_ozeti\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P434_EXIT%
