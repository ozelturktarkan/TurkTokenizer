@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "P160_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P160_PYTHON%" goto missing
echo P160-R1: Kayitli 237849 parametreli modelden devam.
echo 512 egitim adimi TAMAM. Yeniden egitim veya maliyet olcumu yapilmaz.
echo Sadece tani, modele ozel A2 ve regresyon. Ust sinir 20 dakika.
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
