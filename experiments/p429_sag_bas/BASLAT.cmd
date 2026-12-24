@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P429_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P429 - 29 baglantida sag bas. Yerel CPU.
if not exist "%P429_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P429_PYTHON%" -B -u -X utf8 -m experiments.p429_sag_bas.run
set "P429_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p429_sag_bas\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P429_EXIT%
