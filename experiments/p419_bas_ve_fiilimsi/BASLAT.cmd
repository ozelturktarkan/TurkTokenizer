@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P419_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P419 - Rakip baslar ve fiilimsi okumalari. Yerel CPU. Ana TRAIN.
if not exist "%P419_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P419_PYTHON%" -B -u -X utf8 -m experiments.p419_bas_ve_fiilimsi.run
set "P419_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p419_bas_ve_fiilimsi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P419_EXIT%
