@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P422_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P422 - Belirtisiz tamlama baglami. Yerel CPU.
if not exist "%P422_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P422_PYTHON%" -B -u -X utf8 -m experiments.p422_belirtisiz_tamlama.run
set "P422_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p422_belirtisiz_tamlama\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P422_EXIT%
