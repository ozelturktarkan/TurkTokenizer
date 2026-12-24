@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P500_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P500 - Cogul tamlayan - 423 baglanti ve 13 kontrol - TRAIN. Yerel CPU.
if not exist "%P500_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P500_PYTHON%" -B -u -X utf8 -m experiments.p500_cogul_tamlayan_okumalari.run
set "P500_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p500_cogul_tamlayan_okumalari\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P500_EXIT%
