@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "P170_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if exist "%P170_PYTHON%" goto run
echo Yerel Python bulunamadi: "%P170_PYTHON%"
set "P170_EXIT=1"
goto finish
:run
echo P170: Yerel tamlayan, iyelik ve belirtme. P169 ile ayni TRAIN kayitlari.
echo Tek CPU tanisi. Egitim, indirme, API veya yapay sure siniri yok.
"%P170_PYTHON%" -B -u experiments\p170_local_genitive\run.py %*
set "P170_EXIT=%ERRORLEVEL%"
echo Sonuc: experiments\p170_local_genitive\SONUC.md
if not "%P170_EXIT%"=="0" echo Ayrinti icin konsol ciktisina ve kosunun run.log dosyasina bak.
:finish
if not defined P170_NO_PAUSE pause
exit /b %P170_EXIT%
