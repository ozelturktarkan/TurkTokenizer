@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P251_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P251: P185 varsayilan, P249 ozel baglamlar. 23478 DEV sozcugu ve 539 kontrol. Egitim yok. Yerel CPU.
if not exist "%P251_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P251_PYTHON%" -B -u -X utf8 -m experiments.p251_scoped_pairs.run %*
set "P251_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P251_EXIT%
echo Durum ve sonuc: experiments\p251_scoped_pairs\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P251_EXIT%
