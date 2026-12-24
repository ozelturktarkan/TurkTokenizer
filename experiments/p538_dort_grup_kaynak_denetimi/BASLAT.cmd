@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P538_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P538 - 310 uyusmazlik - 4 grup - 6937 koruma - kaynak denetimi - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P538_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P538_PYTHON%" -B -u -X utf8 -m experiments.p538_dort_grup_kaynak_denetimi.run
set "P538_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p538_dort_grup_kaynak_denetimi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P538_EXIT%
