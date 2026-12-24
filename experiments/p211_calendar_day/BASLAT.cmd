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
set "P211_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P211: Yedi takvim gunu, yuzde karsi ornegi, 208 cins isim ve dort kisi adi. P185 taban. Yerel CPU, egitim yok.
if not exist "%P211_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if /i not "%~1"=="--check" pause
  exit /b 1
)
"%P211_PYTHON%" -B -u -X utf8 -m experiments.p211_calendar_day.run %*
set "P211_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P211_EXIT%
echo Durum ve sonuc: experiments\p211_calendar_day\status.json ve SONUC.md
pause
exit /b %P211_EXIT%
