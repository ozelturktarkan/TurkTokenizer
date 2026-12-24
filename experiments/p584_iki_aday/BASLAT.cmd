@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P584_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P584_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P584 - 52 konum - 92 kontrol - 6299 cift - dar ve genis - 28450 DEV ve P225.
echo 22112 dogru, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P584_PYTHON%" -B -u -X utf8 -m experiments.p584_iki_aday.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p584_iki_aday\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
