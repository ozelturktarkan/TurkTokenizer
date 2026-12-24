@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P443_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P443 - Sen / se, uzak bas ve aralikli kontroller. Yerel CPU.
if not exist "%P443_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P443_PYTHON%" -B -u -X utf8 -m experiments.p443_sen_se_uzak_bas.run
set "P443_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p443_sen_se_uzak_bas\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P443_EXIT%
