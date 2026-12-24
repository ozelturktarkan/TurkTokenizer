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
set "P224_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P224: Cekimli yer ve kurum baslari, P223 ile eslenmis kisi bagi ve fiziksel ID karsilastirmasi. P185 taban. Yerel CPU, egitim yok.
if not exist "%P224_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P224_PYTHON%" -B -u -X utf8 -m experiments.p224_institution_heads.run %*
set "P224_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P224_EXIT%
echo Durum ve sonuc: experiments\p224_institution_heads\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P224_EXIT%
