@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P472_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P472 - Yuklem ve niteleme - 34 TRAIN, 9 K16.2, 6 karsi ornek. Yerel CPU.
if not exist "%P472_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P472_PYTHON%" -B -u -X utf8 -m experiments.p472_yuklem_niteleme.run
set "P472_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p472_yuklem_niteleme\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P472_EXIT%
