@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P533_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P533 - 4 grup - 481 uyusmazlik - 373 kontrol - 6766 koruma - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P533_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P533_PYTHON%" -B -u -X utf8 -m experiments.p533_kok_tur_ve_hal.run
set "P533_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p533_kok_tur_ve_hal\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P533_EXIT%
