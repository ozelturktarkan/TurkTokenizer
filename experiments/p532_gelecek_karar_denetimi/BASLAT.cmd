@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P532_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P532 - 17 karar - 3 kayip - 14 kazanim - 6764 koruma - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P532_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P532_PYTHON%" -B -u -X utf8 -m experiments.p532_gelecek_karar_denetimi.run
set "P532_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p532_gelecek_karar_denetimi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P532_EXIT%
