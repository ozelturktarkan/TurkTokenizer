@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P259_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P259: P21 ic arsivinde yeni sozcuk bicimleri. A1 ve A3. Yerel CPU.
if not exist "%P259_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P259_PYTHON%" -B -u -X utf8 -m experiments.p259_unseen_forms.run %*
set "P259_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P259_EXIT%
echo Durum ve sonuc: experiments\p259_unseen_forms\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P259_EXIT%
