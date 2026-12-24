@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P178_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P178_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  exit /b 1
)
echo P178: Tam TRAIN epoch'lari. Best 0/9, ezber sinyali 3/3. Zaman veya epoch tavani yok.
"%P178_PYTHON%" -B -u -X utf8 experiments\p178_epoch_selector\run.py %*
set "P178_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P178_EXIT%
echo Gunluk: experiments\p178_epoch_selector\LATEST_RUN.txt
echo Durum: experiments\p178_epoch_selector\status.json
if not defined P178_NO_PAUSE pause
exit /b %P178_EXIT%
