@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P476_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P476 - -ken ve eylem bagi - 138 + 14 + 1 TRAIN. Yerel CPU.
if not exist "%P476_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P476_PYTHON%" -B -u -X utf8 -m experiments.p476_ken_eylem_bagi.run
set "P476_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p476_ken_eylem_bagi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P476_EXIT%
