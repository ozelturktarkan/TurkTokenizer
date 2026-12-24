@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P467_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P467 - K05.5 ve K09 - 30 hedef, 6 kontrol, P466. Yerel CPU.
if not exist "%P467_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P467_PYTHON%" -B -u -X utf8 -m experiments.p467_kisi_istek_iyelik.run
set "P467_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p467_kisi_istek_iyelik\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P467_EXIT%
