@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P528_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P528 - 20 kayip ve 18 farkli yanlis - 6661 koruma - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P528_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P528_PYTHON%" -B -u -X utf8 -m experiments.p528_gelecek_yol_denetimi.run
set "P528_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p528_gelecek_yol_denetimi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P528_EXIT%
