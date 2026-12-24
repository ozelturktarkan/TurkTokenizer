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
set "P210_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P210: Dort kisi adinda tam ek yolu, kisa zincir karsilastirmasi ve 309 kontrol. P185 taban. Yerel CPU, egitim yok.
if not exist "%P210_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if /i not "%~1"=="--check" pause
  exit /b 1
)
"%P210_PYTHON%" -B -u -X utf8 -m experiments.p210_person_paths.run %*
set "P210_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P210_EXIT%
echo Durum ve sonuc: experiments\p210_person_paths\status.json ve SONUC.md
pause
exit /b %P210_EXIT%
