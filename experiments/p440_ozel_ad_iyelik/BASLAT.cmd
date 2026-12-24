@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P440_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P440 - Ozel adlarda iyelik uyumu ve bes TRAIN bagi. Yerel CPU.
if not exist "%P440_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P440_PYTHON%" -B -u -X utf8 -m experiments.p440_ozel_ad_iyelik.run
set "P440_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p440_ozel_ad_iyelik\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P440_EXIT%
