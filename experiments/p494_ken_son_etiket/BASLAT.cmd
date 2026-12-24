@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P494_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P494 - Genis zaman ve -ken - 146 + 1 + 5 adres - TRAIN. Yerel CPU.
if not exist "%P494_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P494_PYTHON%" -B -u -X utf8 -m experiments.p494_ken_son_etiket.run
set "P494_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p494_ken_son_etiket\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P494_EXIT%
