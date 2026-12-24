@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P460_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P460 - Siklik, teknik kayit ve olcu - 11 + 8 TRAIN konumu. Yerel CPU.
if not exist "%P460_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P460_PYTHON%" -B -u -X utf8 -m experiments.p460_gunluk_anlam.run
set "P460_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p460_gunluk_anlam\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P460_EXIT%
