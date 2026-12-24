@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P515_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P515 - 143 ikinci tekil - uzak bag, 16726 karsilastirma ve 140 kontrol - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P515_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P515_PYTHON%" -B -u -X utf8 -m experiments.p515_iyelik_uzak_bag.run
set "P515_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p515_iyelik_uzak_bag\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P515_EXIT%
