@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P570_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P570_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P570 - 165 cift - 20 alternatif - 22021 koruma - 27 engel - 489 hedef - 28450 DEV ve P225.
echo Yerel CPU. Yalniz aday karsilastirmasi. Egitim, kalibrasyon ve esik aramasi yok.
"%P570_PYTHON%" -B -u -X utf8 -m experiments.p570_iyelik_ve_belirtme.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p570_iyelik_ve_belirtme\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
