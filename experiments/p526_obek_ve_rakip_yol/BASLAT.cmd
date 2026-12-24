@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P526_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P526 - 41 kayip + 15 farkli yanlis - 5 eksik - 6586 koruma - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P526_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P526_PYTHON%" -B -u -X utf8 -m experiments.p526_obek_ve_rakip_yol.run
set "P526_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p526_obek_ve_rakip_yol\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P526_EXIT%
