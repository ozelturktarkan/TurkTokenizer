@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P445_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P445 - Niteleyici ve ad, K15.3 ve K16.2. Alti eski cift ayri. Yerel CPU.
if not exist "%P445_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P445_PYTHON%" -B -u -X utf8 -m experiments.p445_niteleyici_ad.run
set "P445_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p445_niteleyici_ad\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P445_EXIT%
