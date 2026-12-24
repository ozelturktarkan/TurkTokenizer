@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P595_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P595_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P595 - 6 konum - 53 aday - 16 yapay karsit baglam - 28450 DEV ve P225.
echo 22255 dogru, 2 kazanim, 21680 dizi, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P595_PYTHON%" -B -u -X utf8 -m experiments.p595_ad_ve_sahip_cogulu.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p595_ad_ve_sahip_cogulu\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
