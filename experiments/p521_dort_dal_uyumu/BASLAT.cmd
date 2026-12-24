@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P521_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P521 - Dort dal - 11613 ana - 5038 koruma - 100 celiski - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P521_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P521_PYTHON%" -B -u -X utf8 -m experiments.p521_dort_dal_uyumu.run
set "P521_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p521_dort_dal_uyumu\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P521_EXIT%
