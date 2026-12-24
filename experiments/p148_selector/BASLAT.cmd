@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "P148_PYTHON=C:\Program Files\Python311\python.exe"
if not exist "%P148_PYTHON%" set "P148_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if exist "%P148_PYTHON%" goto run
echo Python bulunamadi.
if not defined P148_NO_PAUSE pause
exit /b 1
:run
echo P148: kucuk CPU deneyi, mevcut onbellek ve yeni A2 kalibrasyonu.
echo Eski sonuclar korunur. GPU ve API kullanilmaz.
"%P148_PYTHON%" -B -u experiments\p148_selector\run.py
set "P148_EXIT=%ERRORLEVEL%"
if not "%P148_EXIT%"=="0" goto failed
"%P148_PYTHON%" -B -u experiments\p148_selector\render_report.py
set "P148_EXIT=%ERRORLEVEL%"
if not "%P148_EXIT%"=="0" goto failed
echo BITTI. Sonuc yolu: experiments\p148_selector\LATEST_COMPLETE.txt
goto finish
:failed
echo HATA. Son runs dizinindeki run.log dosyasini ilet.
:finish
if not defined P148_NO_PAUSE pause
exit /b %P148_EXIT%
