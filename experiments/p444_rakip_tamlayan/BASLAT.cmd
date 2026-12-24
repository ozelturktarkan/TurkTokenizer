@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P444_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P444 - Rakip tamlayan, kisi uyumu ve 8 eski aday cifti. Yerel CPU.
if not exist "%P444_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P444_PYTHON%" -B -u -X utf8 -m experiments.p444_rakip_tamlayan.run
set "P444_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p444_rakip_tamlayan\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P444_EXIT%
