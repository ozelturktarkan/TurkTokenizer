@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P513_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P513 - 18 + 213 TRAIN - iyelik, turetme ve 69 koruma - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P513_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P513_PYTHON%" -B -u -X utf8 -m experiments.p513_iyelik_bag_kaniti.run
set "P513_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p513_iyelik_bag_kaniti\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P513_EXIT%
