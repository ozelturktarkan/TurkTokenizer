@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P482_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P482 - Kok ve gorev - 11 coklu, 346 koruma, 5 uyari TRAIN. Yerel CPU.
if not exist "%P482_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P482_PYTHON%" -B -u -X utf8 -m experiments.p482_kok_ve_gorev.run
set "P482_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p482_kok_ve_gorev\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P482_EXIT%
