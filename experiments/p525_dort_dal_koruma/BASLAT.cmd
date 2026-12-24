@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P525_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P525 - 4 dal - 1580 uyusmazlik - 6044 koruma - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P525_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P525_PYTHON%" -B -u -X utf8 -m experiments.p525_dort_dal_koruma.run
set "P525_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p525_dort_dal_koruma\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P525_EXIT%
