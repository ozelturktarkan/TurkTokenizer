@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P252_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P252: TRAIN, CALIB ve sabit esikle DEV. A2 guven modeli. Yerel CPU.
if not exist "%P252_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P252_PYTHON%" -B -u -X utf8 -m experiments.p252_agreement_gate.run %*
set "P252_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P252_EXIT%
echo Durum ve sonuc: experiments\p252_agreement_gate\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P252_EXIT%
