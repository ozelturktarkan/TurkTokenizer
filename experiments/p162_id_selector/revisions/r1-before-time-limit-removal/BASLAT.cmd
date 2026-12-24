@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "P162_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P162_PYTHON%" goto missing
echo P162-R1: Ayni ID secici, toplu GPU aktarimi. Hazir veri yeniden kullanilir.
echo En fazla 4096 TRAIN + 512 dogrulama; tek model, tek tohum.
echo Best yoksa 9 epoch; yeni best ile 0/9. Oran 1.5 ustu 3 epoch ise guvenli best.
echo Once 8 adim maliyet olcumu. Egitim 10, toplam kosu en fazla 20 dakika.
echo Indirme, kurulum veya API cagrisi yok. GPU ayirma siniri 4 GiB.
"%P162_PYTHON%" -B -u experiments\p162_id_selector\run.py %*
set "P162_EXIT=%ERRORLEVEL%"
if "%P162_EXIT%"=="0" goto finish
if "%P162_EXIT%"=="2" goto budget
echo HATA: experiments\p162_id_selector\SONUC.md ve LATEST_RUN.txt konumundaki run.log dosyasina bak.
goto finish
:budget
echo BUTCE KORUMASI veya ikinci kosu engeli. Yukaridaki aciklamaya ve SONUC.md dosyasina bak.
goto finish
:missing
echo Mevcut yerel P145 Python ortami bulunamadi. Otomatik kurulum yapilmadi.
set "P162_EXIT=1"
:finish
if not defined P162_NO_PAUSE pause
exit /b %P162_EXIT%
