@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P514_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P514 - 807 adres disinda TRAIN - ikinci ve ucuncu tekil iyelik - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P514_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P514_PYTHON%" -B -u -X utf8 -m experiments.p514_iyelik_train_aktarimi.run
set "P514_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p514_iyelik_train_aktarimi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P514_EXIT%
