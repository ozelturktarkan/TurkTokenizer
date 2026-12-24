@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P539_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P539 - 59 karar - 4 grup - 6966 koruma - erteleme ve BPE analizi - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P539_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P539_PYTHON%" -B -u -X utf8 -m experiments.p539_karar_ve_erteleme.run
set "P539_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p539_karar_ve_erteleme\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P539_EXIT%
