@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P579_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P579_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P579 - 23 karar - 14 kazanim - 9 kayip - baglam ve soru kontrolu - 28450 DEV ve P225.
echo 22056 dogru, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P579_PYTHON%" -B -u -X utf8 -m experiments.p579_baglam_ve_koruma.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p579_baglam_ve_koruma\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
