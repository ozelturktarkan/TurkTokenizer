@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P477_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P477 - -ken ve yargi siniri - 138 + 14 + 1 TRAIN. Yerel CPU.
if not exist "%P477_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P477_PYTHON%" -B -u -X utf8 -m experiments.p477_ken_yargi_siniri.run
set "P477_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p477_ken_yargi_siniri\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P477_EXIT%
