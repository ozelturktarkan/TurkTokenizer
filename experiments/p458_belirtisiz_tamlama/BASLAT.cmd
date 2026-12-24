@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P458_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P458 - K03.3 - 15 TRAIN konumu + 2 kontrol. Yerel CPU.
if not exist "%P458_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P458_PYTHON%" -B -u -X utf8 -m experiments.p458_belirtisiz_tamlama.run
set "P458_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p458_belirtisiz_tamlama\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P458_EXIT%
