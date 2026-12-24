@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P179_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P179_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  exit /b 1
)
echo P179: nesne ve isim tamlamasi. CPU, modele ozel A2, sure siniri yok.
"%P179_PYTHON%" -B -u -X utf8 experiments\p179_object_phrase\run.py %*
set "P179_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P179_EXIT%
echo Durum ve sonuc: experiments\p179_object_phrase\status.json ve SONUC.md
echo Gunluk: experiments\p179_object_phrase\LATEST_RUN.txt konumundaki run.log
if not defined P179_NO_PAUSE pause
exit /b %P179_EXIT%
