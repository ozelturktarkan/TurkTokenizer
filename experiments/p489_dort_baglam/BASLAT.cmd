@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P489_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P489 - Dort grup - 20 kaynak farki, 198 koruma TRAIN. Yerel CPU.
if not exist "%P489_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P489_PYTHON%" -B -u -X utf8 -m experiments.p489_dort_baglam.run
set "P489_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p489_dort_baglam\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P489_EXIT%
