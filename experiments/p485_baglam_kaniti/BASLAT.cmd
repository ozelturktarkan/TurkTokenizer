@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P485_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P485 - Baglam kaniti - 198 soru, 177 adres, 20 diger fark TRAIN. Yerel CPU.
if not exist "%P485_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P485_PYTHON%" -B -u -X utf8 -m experiments.p485_baglam_kaniti.run
set "P485_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p485_baglam_kaniti\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P485_EXIT%
