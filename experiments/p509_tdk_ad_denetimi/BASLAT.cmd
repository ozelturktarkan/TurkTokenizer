@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P509_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P509 - 807 konum - 90 hedef + 717 kontrol - 318 maddeye kadar TDK sorgusu - egitim yok. Yerel CPU.
echo Yalniz madde baslari sozluk.gov.tr adresine gider. Cevrimdisi secenek YEREL.cmd.
if not exist "%P509_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P509_PYTHON%" -B -u -X utf8 -m experiments.p509_tdk_ad_denetimi.run --tdk
set "P509_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p509_tdk_ad_denetimi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P509_EXIT%
