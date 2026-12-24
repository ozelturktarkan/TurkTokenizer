@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P430_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P430 - 3532 baglantida sag bas. Yerel CPU.
if not exist "%P430_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P430_PYTHON%" -B -u -X utf8 -m experiments.p430_sag_bas_kapsami.run
set "P430_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p430_sag_bas_kapsami\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P430_EXIT%
