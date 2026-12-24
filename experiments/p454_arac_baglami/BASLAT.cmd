@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P454_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P454 - K19.1 - 37 TRAIN konumu, 49 ayri kontrol. Yerel CPU.
if not exist "%P454_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P454_PYTHON%" -B -u -X utf8 -m experiments.p454_arac_baglami.run
set "P454_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p454_arac_baglami\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P454_EXIT%
