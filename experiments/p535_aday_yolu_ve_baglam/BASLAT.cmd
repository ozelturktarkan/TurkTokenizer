@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P535_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P535 - 134 karar - 15 aday yolu - 6856 koruma - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P535_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P535_PYTHON%" -B -u -X utf8 -m experiments.p535_aday_yolu_ve_baglam.run
set "P535_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p535_aday_yolu_ve_baglam\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P535_EXIT%
