@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P512_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P512 - 46 + 185 TRAIN - tamlayan, zarf, fiilimsi ve 69 koruma - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P512_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P512_PYTHON%" -B -u -X utf8 -m experiments.p512_tamlayan_zarf_bagi.run
set "P512_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p512_tamlayan_zarf_bagi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P512_EXIT%
