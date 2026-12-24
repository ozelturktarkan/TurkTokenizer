@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P452_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P452 - K19.2 ve K19.3. 10 TRAIN konumu. Yerel CPU.
if not exist "%P452_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P452_PYTHON%" -B -u -X utf8 -m experiments.p452_fiil_tabani.run
set "P452_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p452_fiil_tabani\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P452_EXIT%
