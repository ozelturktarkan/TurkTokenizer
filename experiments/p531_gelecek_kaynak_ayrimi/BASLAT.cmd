@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P531_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P531 - 4 grup - 386 uyusmazlik - kaynak ayrimi - 6753 koruma - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P531_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P531_PYTHON%" -B -u -X utf8 -m experiments.p531_gelecek_kaynak_ayrimi.run
set "P531_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p531_gelecek_kaynak_ayrimi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P531_EXIT%
