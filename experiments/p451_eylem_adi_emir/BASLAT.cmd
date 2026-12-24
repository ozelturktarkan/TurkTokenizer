@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P451_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P451 - K08.1 - K08.4. 33 TRAIN konumu, 16 ayri tasarim. Yerel CPU.
if not exist "%P451_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P451_PYTHON%" -B -u -X utf8 -m experiments.p451_eylem_adi_emir.run
set "P451_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p451_eylem_adi_emir\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P451_EXIT%
