@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P463_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P463 - K18.1 - Yerel bag - 5 yeniden, 6 olumsuz fiil, 7 koruma. Yerel CPU.
if not exist "%P463_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P463_PYTHON%" -B -u -X utf8 -m experiments.p463_yerel_bag.run
set "P463_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p463_yerel_bag\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P463_EXIT%
