@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P464_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P464 - K08 ve K18.1 - 8 konum, 2 eksik kaynak yolu. Yerel CPU.
if not exist "%P464_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P464_PYTHON%" -B -u -X utf8 -m experiments.p464_eylem_adi_yerel_bag.run
set "P464_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p464_eylem_adi_yerel_bag\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P464_EXIT%
