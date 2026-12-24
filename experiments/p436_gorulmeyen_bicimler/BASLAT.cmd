@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P436_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P436 - TRAIN yeni bicim ve kok denetimi. Yerel CPU.
if not exist "%P436_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P436_PYTHON%" -B -u -X utf8 -m experiments.p436_gorulmeyen_bicimler.run
set "P436_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p436_gorulmeyen_bicimler\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P436_EXIT%
