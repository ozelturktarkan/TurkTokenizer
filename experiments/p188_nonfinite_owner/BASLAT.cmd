@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P188_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P188_PYTHON%" (
  echo P188 yerel Python ortami bulunamadi.
  exit /b 1
)
echo P188: Fiilimsi oznesi ve nesnesi icin A3 duzeltmesi, ayri A2.
echo 40 bag, 3 kazanim, Hollywood gozlemi ve DEV karsilastirmasi. Yerel CPU.
"%P188_PYTHON%" -B -u -X utf8 -m experiments.p188_nonfinite_owner.run %*
set "P188_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P188_EXIT%
echo Durum ve sonuc: experiments\p188_nonfinite_owner\status.json ve SONUC.md
if not defined P188_NO_PAUSE pause
exit /b %P188_EXIT%
