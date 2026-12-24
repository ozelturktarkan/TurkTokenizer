@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P534_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P534 - 260 karar - 52 kayip - 46 ek eslesme - 6812 koruma - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P534_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P534_PYTHON%" -B -u -X utf8 -m experiments.p534_kok_ve_bag_secimi.run
set "P534_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p534_kok_ve_bag_secimi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P534_EXIT%
