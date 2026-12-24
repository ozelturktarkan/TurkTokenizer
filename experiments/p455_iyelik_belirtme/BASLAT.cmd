@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P455_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P455 - K04.1 ve K04.3 - 12 TRAIN konumu. Yerel CPU.
if not exist "%P455_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P455_PYTHON%" -B -u -X utf8 -m experiments.p455_iyelik_belirtme.run
set "P455_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p455_iyelik_belirtme\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P455_EXIT%
