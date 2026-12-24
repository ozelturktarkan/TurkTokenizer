@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P586_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P586_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P586 - 82 ne - 2 kayip ve 19 kazanim - kalip ve baglam - 28450 DEV ve P225.
echo 22159 dogru, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P586_PYTHON%" -B -u -X utf8 -m experiments.p586_ne_ve_kalip.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p586_ne_ve_kalip\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
