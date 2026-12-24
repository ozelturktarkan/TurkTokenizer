@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P456_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P456 - K04.1 K04.2 K04.3 - 17 TRAIN konumu. Yerel CPU.
if not exist "%P456_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P456_PYTHON%" -B -u -X utf8 -m experiments.p456_nesne_hali.run
set "P456_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p456_nesne_hali\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P456_EXIT%
