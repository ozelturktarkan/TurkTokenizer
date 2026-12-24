@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P418_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P418 - Tamlayan ve tamlanan. Yerel CPU. Ana TRAIN.
if not exist "%P418_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P418_PYTHON%" -B -u -X utf8 -m experiments.p418_tamlayan_tamlanan.run
set "P418_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p418_tamlayan_tamlanan\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P418_EXIT%
