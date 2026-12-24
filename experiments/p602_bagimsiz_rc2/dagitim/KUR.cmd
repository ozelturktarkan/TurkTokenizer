@echo off
setlocal
cd /d "%~dp0" || exit /b 1
where py.exe >nul 2>nul
if errorlevel 1 goto normal
py -3.11 -I -B -X utf8 kur.py
goto sonuc
:normal
python -I -B -X utf8 kur.py
:sonuc
set "CODE=%ERRORLEVEL%"
if "%CODE%"=="0" echo Tamam. .venv\Scripts\python.exe -I -X utf8 -m turktokenizer_p601 "Bugun hava guzel."
if not "%CODE%"=="0" echo Kurulum tamamlanamadi. Python 3.11 x64 ve temiz, kisa bir dizin kullanin.
if "%~1"=="" pause
exit /b %CODE%
