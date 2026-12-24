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
set "P221_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P221: 76 yalin soyadi, A2 siklik duzeltmesi ve kisi/cadde karsilastirmasi. P185 taban. Yerel CPU, egitim yok.
if not exist "%P221_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P221_PYTHON%" -B -u -X utf8 -m experiments.p221_surname_reference.run %*
set "P221_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P221_EXIT%
echo Durum ve sonuc: experiments\p221_surname_reference\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P221_EXIT%
