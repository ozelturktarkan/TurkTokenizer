@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P564_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P564_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P564 - P185 - 258 konum - 21975 koruma - 489 hedef - 28450 DEV ve P225.
echo Yerel CPU. Egitim, kalibrasyon ve esik aramasi yok.
"%P564_PYTHON%" -B -u -X utf8 -m experiments.p564_kabul_ve_ret.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p564_kabul_ve_ret\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
