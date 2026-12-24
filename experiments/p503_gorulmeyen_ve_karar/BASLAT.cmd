@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P503_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P503 - Gorulmeyen bicimler ve karar - 32385 ic gelistirme konumu - egitim yok. Yerel CPU.
if not exist "%P503_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P503_PYTHON%" -B -u -X utf8 -m experiments.p503_gorulmeyen_ve_karar.run
set "P503_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p503_gorulmeyen_ve_karar\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P503_EXIT%
