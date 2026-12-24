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
set "P225_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P225: 512 yeni web belgesinde kor P21 ve P185 kok ve tam yol ID olcumu. Yerel CPU, egitim yok.
if not exist "%P225_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P225_PYTHON%" -B -u -X utf8 -m experiments.p225_blind_paths.run %*
set "P225_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P225_EXIT%
echo Durum ve sonuc: experiments\p225_blind_paths\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P225_EXIT%
