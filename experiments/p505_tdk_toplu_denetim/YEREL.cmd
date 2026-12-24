@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P505_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P505 - 18 + 10 ve 416 cift - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P505_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P505_PYTHON%" -B -u -X utf8 -m experiments.p505_tdk_toplu_denetim.run --yerel
set "P505_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p505_tdk_toplu_denetim\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P505_EXIT%
