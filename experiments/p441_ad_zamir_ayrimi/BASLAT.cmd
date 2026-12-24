@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P441_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P441 - Ad ve zamir ayrimi, 23 TRAIN bagi ve 9 tasarim. Yerel CPU.
if not exist "%P441_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P441_PYTHON%" -B -u -X utf8 -m experiments.p441_ad_zamir_ayrimi.run
set "P441_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p441_ad_zamir_ayrimi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P441_EXIT%
