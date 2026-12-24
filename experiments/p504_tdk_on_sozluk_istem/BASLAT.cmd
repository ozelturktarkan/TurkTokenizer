@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P504_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P504 - TDK on sozluk ve fiil istemleri - 635 + 132 - ag yok - egitim yok. Yerel CPU.
if not exist "%P504_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P504_PYTHON%" -B -u -X utf8 -m experiments.p504_tdk_on_sozluk_istem.run
set "P504_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p504_tdk_on_sozluk_istem\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P504_EXIT%
