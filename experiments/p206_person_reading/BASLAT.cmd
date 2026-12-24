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
set "P206_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P206: Ozel ad ve cins isim. Belge ayrimli A2 kalibrasyonu ve DEV kontrolu. Yerel CPU.
if not exist "%P206_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if /i not "%~1"=="--check" pause
  exit /b 1
)
"%P206_PYTHON%" -B -u -X utf8 -m experiments.p206_person_reading.run %*
set "P206_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P206_EXIT%
echo Durum ve sonuc: experiments\p206_person_reading\status.json ve SONUC.md
pause
exit /b %P206_EXIT%
