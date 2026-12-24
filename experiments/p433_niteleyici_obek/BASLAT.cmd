@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P433_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P433 - niteleyici ve iyelik obegi. Yerel CPU.
if not exist "%P433_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P433_PYTHON%" -B -u -X utf8 -m experiments.p433_niteleyici_obek.run
set "P433_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p433_niteleyici_obek\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P433_EXIT%
