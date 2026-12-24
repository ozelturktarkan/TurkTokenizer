@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P487_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P487 - Obek siniri ve -ken - 13 erteleme, 185 koruma TRAIN. Yerel CPU.
if not exist "%P487_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P487_PYTHON%" -B -u -X utf8 -m experiments.p487_ken_obek_siniri.run
set "P487_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p487_ken_obek_siniri\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P487_EXIT%
