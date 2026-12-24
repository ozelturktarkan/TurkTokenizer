@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P544_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P544_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P544 - 21 karar, 307 odak, 20672 sutun. Yerel CPU. Egitim yok.
"%P544_PYTHON%" -B -X utf8 -m experiments.p544_a3_katki_ayrimi.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p544_a3_katki_ayrimi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
