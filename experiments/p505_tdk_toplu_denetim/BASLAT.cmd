@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P505_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P505 - 18 + 10 ve 416 cift - 409 maddeye kadar TDK sorgusu - egitim yok. Yerel CPU.
echo Yalniz madde baslari sozluk.gov.tr adresine gider. Cevrimdisi secenek YEREL.cmd.
if not exist "%P505_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P505_PYTHON%" -B -u -X utf8 -m experiments.p505_tdk_toplu_denetim.run --tdk
set "P505_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p505_tdk_toplu_denetim\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P505_EXIT%
