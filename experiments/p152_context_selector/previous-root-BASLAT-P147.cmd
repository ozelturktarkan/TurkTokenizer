@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "P147_PYTHON=C:\Program Files\Python311\python.exe"
if exist "%P147_PYTHON%" goto run
set "P147_PYTHON=%~dp0experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if exist "%P147_PYTHON%" goto run
echo Python bulunamadi. Bu ekrani ve hata mesajini Codex'e ilet.
if not defined P147_NO_PAUSE pause
exit /b 1
:run
echo P147: CPU denetimi. Egitim, API ve GPU kullanilmaz.
echo Her calistirma yeni sonuc dizini acar; eski sonuclar korunur.
"%P147_PYTHON%" -B -u "%~dp0experiments\p147_selector\run.py" %*
set "P147_EXIT=%ERRORLEVEL%"
if not "%P147_EXIT%"=="0" goto failed
echo BITTI. Sonuc konumu: experiments\p147_selector\SON_KOSU.txt
echo Codex'e P147 bitti diyebilirsin.
goto finish
:failed
echo HATA. experiments\p147_selector\runs altindaki son run.log dosyasini ilet.
:finish
if not defined P147_NO_PAUSE pause
exit /b %P147_EXIT%
