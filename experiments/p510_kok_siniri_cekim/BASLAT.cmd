@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P510_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P510 - 807 TRAIN - kok siniri, cekim ve iyelik - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P510_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P510_PYTHON%" -B -u -X utf8 -m experiments.p510_kok_siniri_cekim.run
set "P510_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p510_kok_siniri_cekim\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P510_EXIT%
