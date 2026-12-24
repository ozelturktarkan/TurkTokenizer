@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P250_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P250: Regresyon. P185, P248, P249. 23478 DEV sozcugu ve arsiv kontrolleri. Egitim yok. Yerel CPU.
if not exist "%P250_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P250_PYTHON%" -B -u -X utf8 -m experiments.p250_regression.run %*
set "P250_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P250_EXIT%
echo Durum ve sonuc: experiments\p250_regression\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P250_EXIT%
