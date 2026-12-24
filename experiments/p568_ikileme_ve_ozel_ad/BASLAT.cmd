@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P568_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P568_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P568 - P566 ve P567 - 9 kayip - 10 engel - 8 kontrol - 22021 koruma - 489 hedef - 28450 DEV ve P225.
echo Yerel CPU. Egitim, kalibrasyon ve esik aramasi yok.
"%P568_PYTHON%" -B -u -X utf8 -m experiments.p568_ikileme_ve_ozel_ad.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p568_ikileme_ve_ozel_ad\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
