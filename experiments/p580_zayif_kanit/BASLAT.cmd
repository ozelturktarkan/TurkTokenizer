@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P580_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P580_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P580 - 10 konum - 8 farkli ve 2 ortak kimlik - 224 kontrol - 28450 DEV ve P225.
echo 22070 dogru, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P580_PYTHON%" -B -u -X utf8 -m experiments.p580_zayif_kanit.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p580_zayif_kanit\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
