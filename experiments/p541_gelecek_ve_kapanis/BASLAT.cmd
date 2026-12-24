@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P541_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P541 - 146 karar - K16.2 - 4 grup - 6981 koruma - genel kapanis - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P541_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P541_PYTHON%" -B -u -X utf8 -m experiments.p541_gelecek_ve_kapanis.run
set "P541_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p541_gelecek_ve_kapanis\status.json , SONUC.md ve KAPANIS.md
if "%~1"=="" pause
exit /b %P541_EXIT%
