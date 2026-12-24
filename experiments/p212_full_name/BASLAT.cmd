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
set "P212_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P212: Baska TRAIN belgesinde tam kurum veya sokak adi, bes hedef, 208 cins isim. P185 taban. Yerel CPU, egitim yok.
if not exist "%P212_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P212_PYTHON%" -B -u -X utf8 -m experiments.p212_full_name.run %*
set "P212_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P212_EXIT%
echo Durum ve sonuc: experiments\p212_full_name\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P212_EXIT%
