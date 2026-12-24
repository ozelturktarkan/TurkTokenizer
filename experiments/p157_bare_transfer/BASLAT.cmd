@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "P157_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P157_PYTHON%" goto missing
echo P157: Yalin kok turunden ekli mevcut adaya aktarim + yeni A2.
echo Kucuk CPU modeli, en fazla 64 optimizasyon adimi. GPU/indirme/API yok.
echo Toplam ust sinir 15 dakika. Otomatik tekrar veya P21'e terfi yok.
echo Gunluk ve sonuc: experiments\p157_bare_transfer
"%P157_PYTHON%" -B -u experiments\p157_bare_transfer\run.py %*
set "P157_EXIT=%ERRORLEVEL%"
if "%P157_EXIT%"=="0" goto finish
echo HATA: status.json ve LATEST_RUN.txt ile kosunun run.log dosyasina bak.
goto finish
:missing
echo Yerel P145 Python ortami bulunamadi. Otomatik indirme veya kurulum yapilmadi.
set "P157_EXIT=1"
:finish
if not defined P157_NO_PAUSE pause
exit /b %P157_EXIT%
