@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P594_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P594_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P594 - 8 konum - 70 aday - 16 yapay karsit baglam - 28450 DEV ve P225.
echo 22253 dogru, 6 kazanim, 21678 dizi, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P594_PYTHON%" -B -u -X utf8 -m experiments.p594_karsit_baglam.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p594_karsit_baglam\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
