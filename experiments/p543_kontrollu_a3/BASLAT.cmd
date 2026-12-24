@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P543_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P543_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
if not exist "%~dp0onay.json" (
  echo P543 inceleme bekliyor. Egitim baslatilmadi. INCELEME.md dosyasina bakin.
  if "%~1"=="" pause
  exit /b 0
)
"%P543_PYTHON%" -B -X utf8 -m experiments.p543_kontrollu_a3.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p543_kontrollu_a3\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
