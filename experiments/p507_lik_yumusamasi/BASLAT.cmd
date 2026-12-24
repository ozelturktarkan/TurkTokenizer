@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P507_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P507 - 7 hedef + 84 kontrol - lik yumusamasi - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P507_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P507_PYTHON%" -B -u -X utf8 -m experiments.p507_lik_yumusamasi.run
set "P507_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p507_lik_yumusamasi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P507_EXIT%
