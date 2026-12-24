@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P466_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P466 - K07.1-4 - 14 hedef, 5 karsit, 1 ek. Yerel CPU.
if not exist "%P466_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P466_PYTHON%" -B -u -X utf8 -m experiments.p466_arayuz_baglari.run
set "P466_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p466_arayuz_baglari\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P466_EXIT%
