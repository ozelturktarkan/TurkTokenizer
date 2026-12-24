@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "HF_HUB_OFFLINE=1"
set "TRANSFORMERS_OFFLINE=1"
set "TOKENIZERS_PARALLELISM=false"
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "CUBLAS_WORKSPACE_CONFIG=:4096:8"
set "P204_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P204: P201 hibrit agirliklari. Iki haber, ikili kok ID kapatma, 3 tohum, sadece olcum. Yerel CUDA.
if not exist "%P204_PYTHON%" (
  echo Projenin yerel CUDA Python ortami bulunamadi.
  if /i not "%~1"=="--check" pause
  exit /b 1
)
"%P204_PYTHON%" -B -u -X utf8 -m experiments.p204_root_pairs.run %*
set "P204_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P204_EXIT%
echo Durum ve sonuc: experiments\p204_root_pairs\status.json ve SONUC.md
pause
exit /b %P204_EXIT%
