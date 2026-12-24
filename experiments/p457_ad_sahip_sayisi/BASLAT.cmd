@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P457_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P457 - K05.1 K05.2 K05.3 - 6 TRAIN konumu + 1 kontrol. Yerel CPU.
if not exist "%P457_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P457_PYTHON%" -B -u -X utf8 -m experiments.p457_ad_sahip_sayisi.run
set "P457_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p457_ad_sahip_sayisi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P457_EXIT%
