@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P527_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P527 - 530 gelecek - 14 cogul bas - 6602 koruma - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P527_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P527_PYTHON%" -B -u -X utf8 -m experiments.p527_gelecek_sifat_fiil.run
set "P527_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p527_gelecek_sifat_fiil\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P527_EXIT%
