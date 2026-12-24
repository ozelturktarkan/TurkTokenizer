@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P506_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P506 - 52 + 6 + 12 + 21 - kok ve turetme siniri - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P506_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P506_PYTHON%" -B -u -X utf8 -m experiments.p506_kok_turetme_siniri.run
set "P506_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p506_kok_turetme_siniri\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P506_EXIT%
