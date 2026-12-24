@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P446_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P446 - Tarz zarfi ve ad nitelemesi, K15.2 ve K15.3. 36 konum. Alti eski cift ayri. Yerel CPU.
if not exist "%P446_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P446_PYTHON%" -B -u -X utf8 -m experiments.p446_tarz_niteleme.run
set "P446_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p446_tarz_niteleme\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P446_EXIT%
