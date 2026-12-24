@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P420_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P420 - Tamlayan turu ve kisi uyumu. Yerel CPU. Ana TRAIN.
if not exist "%P420_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P420_PYTHON%" -B -u -X utf8 -m experiments.p420_tamlayan_turu_kisi.run
set "P420_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p420_tamlayan_turu_kisi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P420_EXIT%
