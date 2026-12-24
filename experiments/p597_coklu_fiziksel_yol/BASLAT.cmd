@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P597_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P597_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P597 - P596 genis - 9 konum - 39 aday - 49 fiziksel yol - 28450 DEV ve P225.
echo 22255 dogru, 8 koruma, 21680 dizi, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P597_PYTHON%" -B -u -X utf8 -m experiments.p597_coklu_fiziksel_yol.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p597_coklu_fiziksel_yol\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
