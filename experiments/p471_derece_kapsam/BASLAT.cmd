@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P471_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P471 - Derece ve kapsam - 27 TRAIN, 5 karsi ornek, 2 CALIB. Yerel CPU.
if not exist "%P471_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P471_PYTHON%" -B -u -X utf8 -m experiments.p471_derece_kapsam.run
set "P471_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p471_derece_kapsam\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P471_EXIT%
