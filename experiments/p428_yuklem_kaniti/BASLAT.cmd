@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P428_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P428 - 29 baglantida yuklem kaniti. Yerel CPU.
if not exist "%P428_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P428_PYTHON%" -B -u -X utf8 -m experiments.p428_yuklem_kaniti.run
set "P428_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p428_yuklem_kaniti\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P428_EXIT%
