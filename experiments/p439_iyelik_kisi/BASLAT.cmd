@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P439_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P439 - Iyelik kisisi, K04.2 ve TRAIN denetimi. Yerel CPU.
if not exist "%P439_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P439_PYTHON%" -B -u -X utf8 -m experiments.p439_iyelik_kisi.run
set "P439_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p439_iyelik_kisi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P439_EXIT%
