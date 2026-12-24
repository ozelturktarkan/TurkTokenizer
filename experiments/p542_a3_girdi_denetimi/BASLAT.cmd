@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P542_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P542 - 98 isaret - A3 girdileri - P21 egitim verisi denetimi - yerel CPU - egitim yok.
if not exist "%P542_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P542_PYTHON%" -B -X utf8 -m experiments.p542_a3_girdi_denetimi.run
set "P542_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p542_a3_girdi_denetimi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P542_EXIT%
