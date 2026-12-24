@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P442_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P442 - Iyelik, hal ve obek siniri. 5 uyusmazlik ve 5 kontrol. Yerel CPU.
if not exist "%P442_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P442_PYTHON%" -B -u -X utf8 -m experiments.p442_iyelik_hal_obek.run
set "P442_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p442_iyelik_hal_obek\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P442_EXIT%
