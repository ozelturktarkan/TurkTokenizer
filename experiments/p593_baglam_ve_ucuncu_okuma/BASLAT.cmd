@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P593_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P593_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P593 - 14 konum - 129 aday - baglam ve ucuncu okuma - 28450 DEV ve P225.
echo 22247 dogru, 9 kazanim, 21672 dizi, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P593_PYTHON%" -B -u -X utf8 -m experiments.p593_baglam_ve_ucuncu_okuma.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p593_baglam_ve_ucuncu_okuma\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
