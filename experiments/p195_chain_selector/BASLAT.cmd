@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "P195_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P195_PYTHON%" (
  echo P195 yerel Python ortami bulunamadi.
  exit /b 1
)
echo P195: Ayni kok ve kok turunde rakip ek zincirleri, yeni A2. P185 ile tam DEV. Yerel CPU.
"%P195_PYTHON%" -B -u -X utf8 -m experiments.p195_chain_selector.run %*
set "P195_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P195_EXIT%
echo Durum ve sonuc: experiments\p195_chain_selector\status.json ve SONUC.md
if not defined P195_NO_PAUSE pause
exit /b %P195_EXIT%
