@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P524_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P524 - 7 uyusmazlik - 7 tarihi - 1022 koruma - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P524_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P524_PYTHON%" -B -u -X utf8 -m experiments.p524_baglam_ve_kaynak.run
set "P524_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p524_baglam_ve_kaynak\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P524_EXIT%
