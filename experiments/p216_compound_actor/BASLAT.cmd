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
set "P216_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P216: Mehmet Can tanigi, ikram ettigi ve tadina baktik. 315 koruma konumu. P185 taban. Yerel CPU, egitim yok.
if not exist "%P216_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P216_PYTHON%" -B -u -X utf8 -m experiments.p216_compound_actor.run %*
set "P216_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P216_EXIT%
echo Durum ve sonuc: experiments\p216_compound_actor\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P216_EXIT%
