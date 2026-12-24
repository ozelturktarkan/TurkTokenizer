@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P468_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P468 - K12 ve K14 - 152 hedef, 1 kontrol, P467. Yerel CPU.
if not exist "%P468_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P468_PYTHON%" -B -u -X utf8 -m experiments.p468_zaman_eylem_zinciri.run
set "P468_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p468_zaman_eylem_zinciri\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P468_EXIT%
