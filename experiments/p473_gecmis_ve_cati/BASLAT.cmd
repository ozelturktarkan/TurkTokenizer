@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P473_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P473 - Gecmis ve cati - 30 TRAIN, 10 karsi ornek. Yerel CPU.
if not exist "%P473_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P473_PYTHON%" -B -u -X utf8 -m experiments.p473_gecmis_ve_cati.run
set "P473_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p473_gecmis_ve_cati\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P473_EXIT%
