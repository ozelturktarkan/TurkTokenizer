@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P569_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P569_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P569 - 5 yer alan - 10 sik sik - 22021 koruma - 27 engel - 489 hedef - 28450 DEV ve P225.
echo Yerel CPU. Egitim, kalibrasyon ve esik aramasi yok.
"%P569_PYTHON%" -B -u -X utf8 -m experiments.p569_kaynak_ve_gorev.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p569_kaynak_ve_gorev\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
