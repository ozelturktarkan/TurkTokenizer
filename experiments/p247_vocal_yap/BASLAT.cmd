@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P247_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P247: Geri vokal + yap. 10 hedef, 3 eski kazanim, 15 zarf. A3 ve yeni A2. Yerel CPU.
if not exist "%P247_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P247_PYTHON%" -B -u -X utf8 -m experiments.p247_vocal_yap.run %*
set "P247_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P247_EXIT%
echo Durum ve sonuc: experiments\p247_vocal_yap\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P247_EXIT%
