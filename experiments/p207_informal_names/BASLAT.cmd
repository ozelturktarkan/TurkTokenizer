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
set "CUDA_VISIBLE_DEVICES=-1"
set "P207_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P207: Kucuk harfli kesmesiz bilinen ozel adlar ve cins isim karsi ornekleri. Yerel CPU, egitim yok.
if not exist "%P207_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if /i not "%~1"=="--check" pause
  exit /b 1
)
"%P207_PYTHON%" -B -u -X utf8 -m experiments.p207_informal_names.run %*
set "P207_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P207_EXIT%
echo Durum ve sonuc: experiments\p207_informal_names\status.json ve SONUC.md
pause
exit /b %P207_EXIT%
