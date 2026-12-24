@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P465_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P465 - K08.2 ve K03.3 - 5 hedef, 36 karsilastirma. Yerel CPU.
if not exist "%P465_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P465_PYTHON%" -B -u -X utf8 -m experiments.p465_eylem_adi_tamlama.run
set "P465_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p465_eylem_adi_tamlama\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P465_EXIT%
