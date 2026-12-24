@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P447_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P447 - Ilk bas ve sonraki eylemler. 36 konum, 3 ek bicim, 6 emir veya istek. Yerel CPU.
if not exist "%P447_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P447_PYTHON%" -B -u -X utf8 -m experiments.p447_eylem_basi.run
set "P447_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p447_eylem_basi\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P447_EXIT%
