@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P523_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P523 - 45 uyusmazlik - 22 eski kayip - 991 koruma - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P523_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P523_PYTHON%" -B -u -X utf8 -m experiments.p523_kayip_ve_koruma.run
set "P523_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p523_kayip_ve_koruma\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P523_EXIT%
