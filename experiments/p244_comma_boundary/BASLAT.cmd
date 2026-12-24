@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P244_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P244: Sozcukler arasinda bosluksuz virgul. 6 hedef, Chandrika, TUKETIM ve 8 ek kayit. Yerel CPU.
if not exist "%P244_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P244_PYTHON%" -B -u -X utf8 -m experiments.p244_comma_boundary.run %*
set "P244_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P244_EXIT%
echo Durum ve sonuc: experiments\p244_comma_boundary\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P244_EXIT%
