@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P245_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P245: Geri isim bagi. 9 sifat hedefi, 14 zarf ve 1 yonelme kontrolu. Yeni A2. Yerel CPU.
if not exist "%P245_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P245_PYTHON%" -B -u -X utf8 -m experiments.p245_geri_nominal.run %*
set "P245_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P245_EXIT%
echo Durum ve sonuc: experiments\p245_geri_nominal\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P245_EXIT%
