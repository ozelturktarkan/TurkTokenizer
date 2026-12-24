@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P426_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P426 - 143 icin baglantisi. Yerel CPU.
if not exist "%P426_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P426_PYTHON%" -B -u -X utf8 -m experiments.p426_icin_baglari.run
set "P426_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p426_icin_baglari\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P426_EXIT%
