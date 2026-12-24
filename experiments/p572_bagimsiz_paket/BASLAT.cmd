@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P572_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P572_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P572 - P571 yerel aday - Windows x64 Python 3.11 - cevrimdisi temiz kurulum.
echo 2497 cumle - 51 parti - P571 ile tam karsilastirma. Egitim ve yayin yok.
"%P572_PYTHON%" -B -u -X utf8 -m experiments.p572_bagimsiz_paket.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p572_bagimsiz_paket\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
