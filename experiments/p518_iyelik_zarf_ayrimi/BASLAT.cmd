@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P518_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P518 - Iyelik ve zarf - 2339 ana - 22 celiski - 112 uyum - 1834 koruma - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P518_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P518_PYTHON%" -B -u -X utf8 -m experiments.p518_iyelik_zarf_ayrimi.run
set "P518_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p518_iyelik_zarf_ayrimi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P518_EXIT%
