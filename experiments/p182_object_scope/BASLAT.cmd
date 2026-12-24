@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P182_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P182_PYTHON%" (
  echo P182 yerel Python ortami bulunamadi.
  exit /b 1
)
echo P182: TRAIN nesne ve tamlama ayrimi, yeni A2, 11 hedef ve iki karsi ornek.
"%P182_PYTHON%" -B -u -X utf8 -m experiments.p182_object_scope.run %*
set "P182_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P182_EXIT%
echo Durum ve sonuc: experiments\p182_object_scope\status.json ve SONUC.md
if not defined P182_NO_PAUSE pause
exit /b %P182_EXIT%
