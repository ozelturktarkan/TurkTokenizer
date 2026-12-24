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
set "P222_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P222: 12 dis TRAIN tanigi, 14 kisi gecisi ve 33 yer/kurum kontrolu. P185 taban. Yerel CPU, egitim yok.
if not exist "%P222_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P222_PYTHON%" -B -u -X utf8 -m experiments.p222_external_witness.run %*
set "P222_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P222_EXIT%
echo Durum ve sonuc: experiments\p222_external_witness\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P222_EXIT%
