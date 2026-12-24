@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P478_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P478 - Uzak eylem bagi - 22 + 2 + 13 + 6 TRAIN. Yerel CPU.
if not exist "%P478_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P478_PYTHON%" -B -u -X utf8 -m experiments.p478_madan_uzak_bag.run
set "P478_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p478_madan_uzak_bag\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P478_EXIT%
