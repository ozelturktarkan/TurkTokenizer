@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P484_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P484 - Alti cift - 351 koruma, 357 kaynak TRAIN. Yerel CPU.
if not exist "%P484_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P484_PYTHON%" -B -u -X utf8 -m experiments.p484_alti_cift.run
set "P484_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p484_alti_cift\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P484_EXIT%
