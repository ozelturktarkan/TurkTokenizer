@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P469_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P469 - K13 - 22 hedef, 2 kontrol, P468. Yerel CPU.
if not exist "%P469_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P469_PYTHON%" -B -u -X utf8 -m experiments.p469_madan_zaman_kosul.run
set "P469_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p469_madan_zaman_kosul\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P469_EXIT%
