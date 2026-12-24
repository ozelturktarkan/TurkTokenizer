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
set "P201_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P201: Ufak Zeka. Yalin ve P185 kok/ek girdisi, 3 eslenmis tohum, yerel CUDA.
if not exist "%P201_PYTHON%" (
  echo Projenin yerel CUDA Python ortami bulunamadi.
  if /i not "%~1"=="--check" pause
  exit /b 1
)
"%P201_PYTHON%" -B -u -X utf8 -m experiments.p201_ufak_hybrid.run %*
set "P201_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P201_EXIT%
echo Durum ve sonuc: experiments\p201_ufak_hybrid\status.json ve SONUC.md
pause
exit /b %P201_EXIT%
