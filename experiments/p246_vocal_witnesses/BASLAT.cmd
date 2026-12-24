@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P246_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P246: Geri vokal. 12 dis TRAIN belgesi, 3 hedef, geri kalanin ve 15 zarf kontrolu. Yerel CPU.
if not exist "%P246_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P246_PYTHON%" -B -u -X utf8 -m experiments.p246_vocal_witnesses.run %*
set "P246_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P246_EXIT%
echo Durum ve sonuc: experiments\p246_vocal_witnesses\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P246_EXIT%
