@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "P149_PYTHON=C:\Program Files\Python311\python.exe"
if not exist "%P149_PYTHON%" set "P149_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if exist "%P149_PYTHON%" goto run
echo Python bulunamadi. Bu hata mesajini ilet.
if not defined P149_NO_PAUSE pause
exit /b 1
:run
echo P149: 24 karsi ornek ve 4 eski hedef. GPU/API/egitim yok.
echo P21 degistirilmez. Bitince Codex'e P149 bitti diyebilirsin.
"%P149_PYTHON%" -B -u experiments\p149_counterexamples\run.py
set "P149_EXIT=%ERRORLEVEL%"
if not "%P149_EXIT%"=="0" goto failed
echo BITTI. Sonuc yolu: experiments\p149_counterexamples\LATEST_COMPLETE.txt
goto finish
:failed
echo HATA. Son kosu yolu: experiments\p149_counterexamples\LATEST_RUN.txt
echo Bu dizindeki run.log dosyasini ilet.
:finish
if not defined P149_NO_PAUSE pause
exit /b %P149_EXIT%
