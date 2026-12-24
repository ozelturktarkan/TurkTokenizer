@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P501_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P501 - 98 isaret, 62 dal, 27512 TRAIN cumlesi - egitim yok. Yerel CPU.
if not exist "%P501_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P501_PYTHON%" -B -u -X utf8 -m experiments.p501_isaret_erisimi.run
set "P501_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p501_isaret_erisimi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P501_EXIT%
