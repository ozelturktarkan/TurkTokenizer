@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P530_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P530 - 4 kural - 7 kayip - 33 kazanim - 6746 koruma - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P530_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P530_PYTHON%" -B -u -X utf8 -m experiments.p530_gelecek_bas_siniri.run
set "P530_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p530_gelecek_bas_siniri\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P530_EXIT%
