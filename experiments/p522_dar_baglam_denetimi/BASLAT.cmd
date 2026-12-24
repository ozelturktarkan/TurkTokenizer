@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P522_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P522 - Dar kosul - 89 odak - 947 koruma - 100 celiski - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P522_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P522_PYTHON%" -B -u -X utf8 -m experiments.p522_dar_baglam_denetimi.run
set "P522_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p522_dar_baglam_denetimi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P522_EXIT%
