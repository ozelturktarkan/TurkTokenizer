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
set "P218_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P218: Yilmaz ve Dogan icin kisi bagi, iki karsi ornek, Hakan referans kontrolu. P185 taban. Yerel CPU, egitim yok.
if not exist "%P218_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P218_PYTHON%" -B -u -X utf8 -m experiments.p218_person_alias.run %*
set "P218_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P218_EXIT%
echo Durum ve sonuc: experiments\p218_person_alias\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P218_EXIT%
