@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P536_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P536 - 363 uyusmazlik - 4 grup - 6884 koruma - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P536_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P536_PYTHON%" -B -u -X utf8 -m experiments.p536_dort_grup_aday_secimi.run
set "P536_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p536_dort_grup_aday_secimi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P536_EXIT%
