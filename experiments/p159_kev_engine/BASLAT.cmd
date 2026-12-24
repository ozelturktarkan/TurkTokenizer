@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "P159_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P159_PYTHON%" goto missing
echo P159: Hazir Kev-0.8B yerel karar motoru. EGITIM YOK.
echo Ilk calistirmada ayri Python ortami ve birkac GB model/paket indirilir.
echo Kurulum en fazla 45 dk, model indirme 30 dk, cikarim 10 dk. Otomatik tekrar yok.
echo 20 mevcut ornek, iki secenek sirasi. API ucreti yok. P21 ve A2 kabul yolu korunur.
"%P159_PYTHON%" -B -u experiments\p159_kev_engine\run.py %*
set "P159_EXIT=%ERRORLEVEL%"
if "%P159_EXIT%"=="0" goto finish
echo HATA: experiments\p159_kev_engine\status.json ve LATEST_RUN.txt dosyalarina bak.
goto finish
:missing
echo Yerel P145 Python ortami bulunamadi.
set "P159_EXIT=1"
:finish
if not defined P159_NO_PAUSE pause
exit /b %P159_EXIT%
