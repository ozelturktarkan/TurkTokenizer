@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P189_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P189_PYTHON%" (
  echo P189 yerel Python ortami bulunamadi.
  exit /b 1
)
echo P189: P185 BPE retleri, TRAIN baglam taniklari, ayri CALIB ve tum DEV. Yerel CPU.
"%P189_PYTHON%" -B -u -X utf8 -m experiments.p189_context_gate.run %*
set "P189_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P189_EXIT%
echo Durum ve sonuc: experiments\p189_context_gate\status.json ve SONUC.md
if not defined P189_NO_PAUSE pause
exit /b %P189_EXIT%
