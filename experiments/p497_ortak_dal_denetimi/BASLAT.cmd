@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P497_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P497 - 26 eski dal - 310 adres ve 3532 bag - TRAIN ve ayri CALIB. Yerel CPU.
if not exist "%P497_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P497_PYTHON%" -B -u -X utf8 -m experiments.p497_ortak_dal_denetimi.run
set "P497_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p497_ortak_dal_denetimi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P497_EXIT%
