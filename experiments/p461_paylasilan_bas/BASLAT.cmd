@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P461_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P461 - K18.2 - Paylasilan bas - 5 baglanti, 3 kalip. Yerel CPU.
if not exist "%P461_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P461_PYTHON%" -B -u -X utf8 -m experiments.p461_paylasilan_bas.run
set "P461_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p461_paylasilan_bas\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P461_EXIT%
