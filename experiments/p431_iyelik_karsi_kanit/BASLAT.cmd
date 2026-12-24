@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P431_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P431 - iyelik karsi kaniti. Yerel CPU.
if not exist "%P431_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P431_PYTHON%" -B -u -X utf8 -m experiments.p431_iyelik_karsi_kanit.run
set "P431_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p431_iyelik_karsi_kanit\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P431_EXIT%
