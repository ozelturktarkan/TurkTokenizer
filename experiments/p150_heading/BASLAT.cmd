@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "P150_PYTHON=C:\Program Files\Python311\python.exe"
if not exist "%P150_PYTHON%" set "P150_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if exist "%P150_PYTHON%" goto run
echo Python bulunamadi. Bu hata mesajini ilet.
if not defined P150_NO_PAUSE pause
exit /b 1
:run
echo P150: tam yol denetimi, dar baslik deneyi ve yeni A2 kalibrasyonu.
echo CPU kullanilir. GPU/API/indirme yok. P21 kararli secimi korunur.
"%P150_PYTHON%" -B -u experiments\p150_heading\run.py > experiments\p150_heading\BASLAT.log 2>&1
set "P150_EXIT=%ERRORLEVEL%"
type experiments\p150_heading\BASLAT.log
if not "%P150_EXIT%"=="0" goto failed
echo BITTI. Codex'e P150 bitti diyebilirsin.
echo Sonuc yolu: experiments\p150_heading\LATEST_COMPLETE.txt
goto finish
:failed
echo HATA. experiments\p150_heading\BASLAT.log dosyasini ilet.
:finish
if not defined P150_NO_PAUSE pause
exit /b %P150_EXIT%
