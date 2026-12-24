@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P171_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if exist "%P171_PYTHON%" goto run
echo Yerel Python bulunamadi: "%P171_PYTHON%"
set "P171_EXIT=1"
goto finish
:run
echo P171: Tamlayan, fiilimsi ve nesne bagi. Yerel CPU, donmus TRAIN kayitlari.
"%P171_PYTHON%" -B -u experiments\p171_nonfinite_object\run.py %*
set "P171_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" goto finish
echo Sonuc: experiments\p171_nonfinite_object\SONUC.md
echo Durum: experiments\p171_nonfinite_object\status.json
:finish
if not defined P171_NO_PAUSE pause
exit /b %P171_EXIT%
