@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "CUBLAS_WORKSPACE_CONFIG=:4096:8"
set "P198_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P198: P185 ve duz BPE, ayni kucuk model ve ayni metin devami. Uc eslenmis tohum. Yerel CUDA.
if not exist "%P198_PYTHON%" (
  echo Projenin CUDA Python ortami bulunamadi.
  if /i not "%~1"=="--check" pause
  exit /b 1
)
"%P198_PYTHON%" -B -u -X utf8 -m experiments.p198_input_lm.run %*
set "P198_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P198_EXIT%
echo Durum ve sonuc: experiments\p198_input_lm\status.json ve SONUC.md
pause
exit /b %P198_EXIT%
