@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P519_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P519 - Obek ve yuklem - 13 odak - 41 zarf - 1834 koruma - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P519_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P519_PYTHON%" -B -u -X utf8 -m experiments.p519_obek_yuklem_bagi.run
set "P519_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p519_obek_yuklem_bagi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P519_EXIT%
