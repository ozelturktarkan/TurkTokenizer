@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P427_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P427 - 30 icin baglantisi. Yerel CPU.
if not exist "%P427_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P427_PYTHON%" -B -u -X utf8 -m experiments.p427_icin_kalan.run
set "P427_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p427_icin_kalan\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P427_EXIT%
