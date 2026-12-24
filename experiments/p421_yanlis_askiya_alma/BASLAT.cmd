@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P421_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P421 - Dort ornekte yanlis askiya alma. Yerel CPU.
if not exist "%P421_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P421_PYTHON%" -B -u -X utf8 -m experiments.p421_yanlis_askiya_alma.run
set "P421_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p421_yanlis_askiya_alma\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P421_EXIT%
