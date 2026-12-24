@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "CUBLAS_WORKSPACE_CONFIG=:4096:8"
set "P200_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P200: P185 ve duz BPE. Ayni TRAIN ve model. 3 yeni tohum, 512 yeni haber, yerel CUDA.
if not exist "%P200_PYTHON%" (
  echo Projenin yerel CUDA Python ortami bulunamadi.
  if /i not "%~1"=="--check" pause
  exit /b 1
)
"%P200_PYTHON%" -B -u -X utf8 -m experiments.p200_fresh_docs.run %*
set "P200_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P200_EXIT%
echo Durum ve sonuc: experiments\p200_fresh_docs\status.json ve SONUC.md
pause
exit /b %P200_EXIT%
