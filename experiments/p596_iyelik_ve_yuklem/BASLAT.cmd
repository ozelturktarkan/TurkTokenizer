@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P596_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P596_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P596 - P594 genis - 8 kayip - 103 aday - 4 karsit ornek - 28450 DEV ve P225.
echo 22255 dogru, 2 kazanim, 21680 dizi, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P596_PYTHON%" -B -u -X utf8 -m experiments.p596_iyelik_ve_yuklem.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p596_iyelik_ve_yuklem\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
