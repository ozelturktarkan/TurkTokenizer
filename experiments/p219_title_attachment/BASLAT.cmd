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
set "P219_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P219: Talat Yilmaz, Mustafa Dogan ve Dogan Holding. P218 korumalari. P185 taban. Yerel CPU, egitim yok.
if not exist "%P219_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P219_PYTHON%" -B -u -X utf8 -m experiments.p219_title_attachment.run %*
set "P219_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P219_EXIT%
echo Durum ve sonuc: experiments\p219_title_attachment\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P219_EXIT%
