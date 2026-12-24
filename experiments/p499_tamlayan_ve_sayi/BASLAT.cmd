@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P499_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P499 - K05 - 423 baglanti ve 13 kontrol - TRAIN. Yerel CPU.
if not exist "%P499_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P499_PYTHON%" -B -u -X utf8 -m experiments.p499_tamlayan_ve_sayi.run
set "P499_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p499_tamlayan_ve_sayi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P499_EXIT%
