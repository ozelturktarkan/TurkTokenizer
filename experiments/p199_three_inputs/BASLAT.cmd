@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "CUBLAS_WORKSPACE_CONFIG=:4096:8"
set "P199_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P199: P185, P197 ve duz BPE. P198 ile ayni veri, model ve butce. Uc yeni P197 egitimi.
if not exist "%P199_PYTHON%" (
  echo Projenin yerel CUDA Python ortami bulunamadi.
  if /i not "%~1"=="--check" pause
  exit /b 1
)
"%P199_PYTHON%" -B -u -X utf8 -m experiments.p199_three_inputs.run %*
set "P199_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P199_EXIT%
echo Durum ve sonuc: experiments\p199_three_inputs\status.json ve SONUC.md
pause
exit /b %P199_EXIT%
