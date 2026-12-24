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
set "P209_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P209: Unvan ve meslek tanigi. Dort dogru, uc yanlis ve 306 kontrol. P185 taban. Yerel CPU, egitim yok.
if not exist "%P209_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if /i not "%~1"=="--check" pause
  exit /b 1
)
"%P209_PYTHON%" -B -u -X utf8 -m experiments.p209_person_witness.run %*
set "P209_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P209_EXIT%
echo Durum ve sonuc: experiments\p209_person_witness\status.json ve SONUC.md
pause
exit /b %P209_EXIT%
