@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P575_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P575_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P575 - 12 karar - 7 kazanim - 5 kayip - 2 kol - 28450 DEV ve P225.
echo 22036 dogru, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P575_PYTHON%" -B -u -X utf8 -m experiments.p575_iyelik_ve_ek_kararlar.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p575_iyelik_ve_ek_kararlar\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
