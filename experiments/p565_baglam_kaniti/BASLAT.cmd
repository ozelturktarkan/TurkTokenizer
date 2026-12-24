@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P565_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P565_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P565 - P185 ve P564 - 63 hedef + 49 kontrol - 46 kazanim - 17 engel - 42 kayip - 28450 DEV ve P225.
echo Yerel CPU. Egitim, kalibrasyon ve esik aramasi yok.
"%P565_PYTHON%" -B -u -X utf8 -m experiments.p565_baglam_kaniti.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p565_baglam_kaniti\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
