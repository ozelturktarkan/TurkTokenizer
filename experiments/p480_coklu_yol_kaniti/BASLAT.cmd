@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P480_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P480 - Coklu yol - 35 soru, 32 adres, 322 koruma, 389 soru TRAIN. Yerel CPU.
if not exist "%P480_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P480_PYTHON%" -B -u -X utf8 -m experiments.p480_coklu_yol_kaniti.run
set "P480_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p480_coklu_yol_kaniti\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P480_EXIT%
