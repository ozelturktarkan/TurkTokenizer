@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P483_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P483 - Kok taniklari - 10 coklu, 347 koruma, 121 tanik TRAIN. Yerel CPU.
if not exist "%P483_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P483_PYTHON%" -B -u -X utf8 -m experiments.p483_kok_taniklari.run
set "P483_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p483_kok_taniklari\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P483_EXIT%
