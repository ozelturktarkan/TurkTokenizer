@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P591_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P591_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P591 - 14 konum - 12 hedef + 2 kontrol - 85 aday - sabit token dizisi - 28450 DEV ve P225.
echo 22226 dogru, 2 kazanim, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P591_PYTHON%" -B -u -X utf8 -m experiments.p591_sabit_dizi_tur.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p591_sabit_dizi_tur\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
