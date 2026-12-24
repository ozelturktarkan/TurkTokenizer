@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "P152_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P152_PYTHON%" goto missing
echo P152: Kucuk cumle-baglami ve tam ek-zinciri secicisinin GPU maliyet pilotu.
echo 2 isinma + 16 olcum adimi. En fazla 5 dakika. Uzun egitime gecmez.
echo Indirme/API yok. P21 korunur. Sonuc kabul basarisi iddiasi degildir.
"%P152_PYTHON%" -B -u experiments\p152_context_selector\run.py %*
set "P152_EXIT=%ERRORLEVEL%"
if "%P152_EXIT%"=="0" goto finish
echo HATA: experiments\p152_context_selector\status.json ve LATEST_RUN.txt dosyalarina bak.
goto finish
:missing
echo P145 CUDA Python ortami bulunamadi. Otomatik kurulum veya CPU egitimi yapilmadi.
set "P152_EXIT=1"
:finish
if not defined P152_NO_PAUSE pause
exit /b %P152_EXIT%
