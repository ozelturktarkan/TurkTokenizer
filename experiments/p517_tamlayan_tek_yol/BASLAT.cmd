@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P517_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P517 - Tamlayan - 1059 ana - 169 dis - 1786 koruma - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P517_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P517_PYTHON%" -B -u -X utf8 -m experiments.p517_tamlayan_tek_yol.run
set "P517_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p517_tamlayan_tek_yol\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P517_EXIT%
