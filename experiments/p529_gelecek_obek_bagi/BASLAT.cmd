@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P529_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P529 - 455 hedef - 4 grup - 6684 koruma - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P529_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P529_PYTHON%" -B -u -X utf8 -m experiments.p529_gelecek_obek_bagi.run
set "P529_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p529_gelecek_obek_bagi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P529_EXIT%
