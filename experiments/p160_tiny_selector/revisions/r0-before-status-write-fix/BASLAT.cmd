@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "P160_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P160_PYTHON%" goto missing
echo P160: Kucuk cumle baglami + tam sirali ek islevi secicisi.
echo Once 8 adim maliyet olcumu; sonra en fazla 2048 TRAIN / 512 adim.
echo Egitim ust siniri 3 dakika, tum pilot ust siniri 20 dakika.
echo GPU ayirma siniri 4 GiB. Indirme, kurulum ve API ucreti yok.
echo P21 korunur. Sonuc ve gunluk: experiments\p160_tiny_selector
"%P160_PYTHON%" -B -u experiments\p160_tiny_selector\run.py %*
set "P160_EXIT=%ERRORLEVEL%"
if "%P160_EXIT%"=="0" goto finish
echo HATA: SONUC.md, status.json ve LATEST_RUN.txt ile kosunun run.log dosyasina bak.
goto finish
:missing
echo Yerel P145 Python ortami bulunamadi. Otomatik kurulum yapilmadi.
set "P160_EXIT=1"
:finish
if not defined P160_NO_PAUSE pause
exit /b %P160_EXIT%
