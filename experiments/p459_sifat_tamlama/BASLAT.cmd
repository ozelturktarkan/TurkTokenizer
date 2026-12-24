@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P459_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P459 - K01.1 ve K03.3 - 19 TRAIN konumu. Yerel CPU.
if not exist "%P459_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P459_PYTHON%" -B -u -X utf8 -m experiments.p459_sifat_tamlama.run
set "P459_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p459_sifat_tamlama\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P459_EXIT%
