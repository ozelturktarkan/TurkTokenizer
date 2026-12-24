@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P174_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if exist "%P174_PYTHON%" goto run
echo Yerel Python bulunamadi: "%P174_PYTHON%"
set "P174_EXIT=1"
goto finish
:run
echo P174: paralel nesne-mastar. On TRAIN kaydi, yerel CPU.
"%P174_PYTHON%" -B -u experiments\p174_parallel_infinitives\run.py %*
set "P174_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" goto finish
echo Rapor: experiments\p174_parallel_infinitives\SONUC.md
echo Durum: experiments\p174_parallel_infinitives\status.json
:finish
if not defined P174_NO_PAUSE pause
exit /b %P174_EXIT%
