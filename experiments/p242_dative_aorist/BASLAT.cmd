@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P242_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P242: Goreve ve iktidara gelir gelmez. Yeni A3 ve A2. Yerel CPU, 4 hedef ve 14 kontrol.
if not exist "%P242_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P242_PYTHON%" -B -u -X utf8 -m experiments.p242_dative_aorist.run %*
set "P242_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P242_EXIT%
echo Durum ve sonuc: experiments\p242_dative_aorist\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P242_EXIT%
