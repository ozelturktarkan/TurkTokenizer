@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P462_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P462 - K18.2 - Ettirgen ve ilgec - 2 yeni baglanti, 5 koruma. Yerel CPU.
if not exist "%P462_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P462_PYTHON%" -B -u -X utf8 -m experiments.p462_ettirgen_ilgec.run
set "P462_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p462_ettirgen_ilgec\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P462_EXIT%
