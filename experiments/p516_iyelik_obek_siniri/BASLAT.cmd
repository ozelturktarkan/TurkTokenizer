@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P516_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P516 - 10 uzak bag - 8 uyusmazlik - 1785 koruma - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P516_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P516_PYTHON%" -B -u -X utf8 -m experiments.p516_iyelik_obek_siniri.run
set "P516_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p516_iyelik_obek_siniri\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P516_EXIT%
