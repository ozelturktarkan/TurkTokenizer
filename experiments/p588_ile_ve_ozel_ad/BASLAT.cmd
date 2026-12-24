@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P588_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P588_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P588 - 109 ile konumu - ozel ad ve obek uyumu - iki kol - 28450 DEV ve P225.
echo 41 kazanim, 22204 dogru, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P588_PYTHON%" -B -u -X utf8 -m experiments.p588_ile_ve_ozel_ad.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p588_ile_ve_ozel_ad\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
