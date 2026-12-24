@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P453_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P453 - K19.1 - 37 TRAIN konumu, 49 ayri kontrol. Yerel CPU.
if not exist "%P453_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P453_PYTHON%" -B -u -X utf8 -m experiments.p453_arac_adi.run
set "P453_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p453_arac_adi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P453_EXIT%
