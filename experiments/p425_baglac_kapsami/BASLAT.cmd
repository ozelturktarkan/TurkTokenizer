@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P425_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P425 - 1845 bagda esgudum incelemesi. Yerel CPU.
if not exist "%P425_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P425_PYTHON%" -B -u -X utf8 -m experiments.p425_baglac_kapsami.run
set "P425_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p425_baglac_kapsami\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P425_EXIT%
