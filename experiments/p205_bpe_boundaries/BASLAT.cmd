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
set "P205_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P205: P185 BPE retleri. P185 BPE, NC-32k ve Gemma + NC. Yerel CPU, egitim yok.
if not exist "%P205_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if /i not "%~1"=="--check" pause
  exit /b 1
)
"%P205_PYTHON%" -B -u -X utf8 -m experiments.p205_bpe_boundaries.run %*
set "P205_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P205_EXIT%
echo Durum ve sonuc: experiments\p205_bpe_boundaries\status.json ve SONUC.md
pause
exit /b %P205_EXIT%
