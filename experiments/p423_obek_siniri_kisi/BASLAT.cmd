@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P423_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P423 - Obek siniri ve yuklem kisisi. Yerel CPU.
if not exist "%P423_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P423_PYTHON%" -B -u -X utf8 -m experiments.p423_obek_siniri_kisi.run
set "P423_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p423_obek_siniri_kisi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P423_EXIT%
