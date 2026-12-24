@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P601_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P601_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P601 - P597 genis canli motor - 2497 cumle - 28450 DEV ve P225 konumu - 51 parti.
echo 238 kazanim, 22259 dogru kabul ve 21680 dizi. Yerel CPU. Egitim ve yayin yok.
"%P601_PYTHON%" -B -u -X utf8 -m experiments.p601_canli_genis.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p601_canli_genis\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
