@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P450_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P450 - K13.6 maksizin ve meksizin. 24 TRAIN, 14 ayri tasarim. Yerel CPU.
if not exist "%P450_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P450_PYTHON%" -B -u -X utf8 -m experiments.p450_maksizin_eylem.run
set "P450_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p450_maksizin_eylem\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P450_EXIT%
