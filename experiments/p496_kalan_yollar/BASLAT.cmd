@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P496_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P496 - Kok, iyelik, cati ve adlasma - 12 adres + 60 kontrol - TRAIN. Yerel CPU.
if not exist "%P496_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P496_PYTHON%" -B -u -X utf8 -m experiments.p496_kalan_yollar.run
set "P496_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p496_kalan_yollar\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P496_EXIT%
