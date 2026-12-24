@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P435_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P435 - TRAIN P21 aday ve referans denetimi. Yerel CPU.
if not exist "%P435_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P435_PYTHON%" -B -u -X utf8 -m experiments.p435_train_aday_denetimi.run
set "P435_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p435_train_aday_denetimi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P435_EXIT%
