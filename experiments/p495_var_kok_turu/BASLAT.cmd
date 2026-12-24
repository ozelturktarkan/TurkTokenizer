@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P495_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P495 - Varlik yukleminde kok turu - 53 + 2 + 5 adres - TRAIN. Yerel CPU.
if not exist "%P495_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P495_PYTHON%" -B -u -X utf8 -m experiments.p495_var_kok_turu.run
set "P495_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p495_var_kok_turu\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P495_EXIT%
