@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P498_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P498 - Eylem adi, eksiz ad ve bas - 5 obek ve 15 iz - TRAIN ve ayri CALIB. Yerel CPU.
if not exist "%P498_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P498_PYTHON%" -B -u -X utf8 -m experiments.p498_eylem_adi_ve_bas.run
set "P498_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p498_eylem_adi_ve_bas\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P498_EXIT%
