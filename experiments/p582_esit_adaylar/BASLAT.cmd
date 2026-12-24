@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P582_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P582_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P582 - 178 esitlik - 4 grup - dar ve genis - 28450 DEV ve P225.
echo 22078 dogru, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P582_PYTHON%" -B -u -X utf8 -m experiments.p582_esit_adaylar.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p582_esit_adaylar\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
