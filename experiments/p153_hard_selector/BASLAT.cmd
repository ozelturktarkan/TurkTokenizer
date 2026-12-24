@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "P153_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P153_PYTHON%" goto missing
echo P153: Zor TRAIN + 128 adim A3 + modele ozel A2 + DEV regresyon pilotu.
echo 384 zor + 128 normal TRAIN ornegi. En fazla 15 dakika. Otomatik tekrar yok.
echo Indirme/API yok. P21 korunur. Sonuc tekrar kullanilan DEV sonucudur; bagimsiz test degildir.
"%P153_PYTHON%" -B -u experiments\p153_hard_selector\run.py %*
set "P153_EXIT=%ERRORLEVEL%"
if "%P153_EXIT%"=="0" goto finish
echo HATA: experiments\p153_hard_selector\status.json ve LATEST_RUN.txt dosyalarina bak.
goto finish
:missing
echo P145 CUDA Python ortami bulunamadi. Otomatik kurulum veya CPU egitimi yapilmadi.
set "P153_EXIT=1"
:finish
if not defined P153_NO_PAUSE pause
exit /b %P153_EXIT%
