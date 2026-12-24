@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P424_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P424 - Ana TRAIN toplu kapsam taramasi. Yerel CPU.
if not exist "%P424_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P424_PYTHON%" -B -u -X utf8 -m experiments.p424_train_kapsam.run
set "P424_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p424_train_kapsam\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P424_EXIT%
