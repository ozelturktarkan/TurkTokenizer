@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P492_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P492 - Yonelme ve uzak baglar - 13 erteleme, 47 koruma - TRAIN. Yerel CPU.
if not exist "%P492_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P492_PYTHON%" -B -u -X utf8 -m experiments.p492_varlik_kapsami.run
set "P492_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p492_varlik_kapsami\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P492_EXIT%
