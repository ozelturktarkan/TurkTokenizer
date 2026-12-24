@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P589_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P589_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P589 - 81 konum - 4 grup - 574 aday - iki kol - 28450 DEV ve P225.
echo 22205 dogru, 41 kazanim, P588 duzeltmesi, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P589_PYTHON%" -B -u -X utf8 -m experiments.p589_dort_grup_baglam.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p589_dort_grup_baglam\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
