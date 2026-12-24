@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P508_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P508 - TRAIN - lik aktarimi ve dogru oneriler - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P508_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P508_PYTHON%" -B -u -X utf8 -m experiments.p508_train_lik_aktarimi.run
set "P508_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p508_train_lik_aktarimi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P508_EXIT%
