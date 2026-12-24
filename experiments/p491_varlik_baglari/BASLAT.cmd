@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P491_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P491 - Dort grupta varlik - 36 erteleme, 24 koruma - TRAIN. Yerel CPU.
if not exist "%P491_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P491_PYTHON%" -B -u -X utf8 -m experiments.p491_varlik_baglari.run
set "P491_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p491_varlik_baglari\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P491_EXIT%
