@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P177_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P177_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  exit /b 1
)
echo P177: Hazir TRAIN ile once A3, sonra belge ayrimli CALIB ile A2. Yerel CPU.
"%P177_PYTHON%" -B -u -X utf8 experiments\p177_document_train\run.py %*
set "P177_EXIT=%ERRORLEVEL%"
if /I "%~1"=="--check" exit /b %P177_EXIT%
echo Gunluk ve kosu: experiments\p177_document_train\LATEST_RUN.txt
echo Durum: experiments\p177_document_train\status.json
if not defined P177_NO_PAUSE pause
exit /b %P177_EXIT%
