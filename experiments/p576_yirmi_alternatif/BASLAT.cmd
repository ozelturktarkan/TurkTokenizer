@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P576_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P576_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P576 - 20 alternatif - 12 tur - 7 ek zinciri veya son tur - 1 kok - 2 kol - 28450 DEV ve P225.
echo 22043 dogru, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P576_PYTHON%" -B -u -X utf8 -m experiments.p576_yirmi_alternatif.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p576_yirmi_alternatif\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
