@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P520_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P520 - Yinelemeli denetim - 18 dal - 6 asama - 6 karsilastirma - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P520_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P520_PYTHON%" -B -u -X utf8 -m experiments.p520_yinelemeli_denetim.run
set "P520_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p520_yinelemeli_denetim\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P520_EXIT%
