@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P577_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P577_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P577 - 7 ek karar - 4 ikileme konumu - ayri kontrol - 28450 DEV ve P225.
echo 22049 dogru, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P577_PYTHON%" -B -u -X utf8 -m experiments.p577_ek_karar_ve_ikileme.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p577_ek_karar_ve_ikileme\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
