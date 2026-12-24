@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P243_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P243: Uc dis TRAIN tanigi ile A2. P242 A3 ve kabul esigi sabit. Yerel CPU, 4 hedef ve 14 kontrol.
if not exist "%P243_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P243_PYTHON%" -B -u -X utf8 -m experiments.p243_dative_witnesses.run %*
set "P243_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P243_EXIT%
echo Durum ve sonuc: experiments\p243_dative_witnesses\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P243_EXIT%
