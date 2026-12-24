@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P481_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P481 - Cati ve ad rakipleri - 17 coklu, 340 koruma, 9 yan etki TRAIN. Yerel CPU.
if not exist "%P481_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P481_PYTHON%" -B -u -X utf8 -m experiments.p481_cati_ve_ad_rakibi.run
set "P481_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p481_cati_ve_ad_rakibi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P481_EXIT%
