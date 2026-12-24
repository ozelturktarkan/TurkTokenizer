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
set "P213_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P213: Eylemi yapan kisi, ad-soyad ve tam ek yolu. 313 konum, 208 cins isim. P185 taban. Yerel CPU, egitim yok.
if not exist "%P213_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P213_PYTHON%" -B -u -X utf8 -m experiments.p213_person_action.run %*
set "P213_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P213_EXIT%
echo Durum ve sonuc: experiments\p213_person_action\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P213_EXIT%
