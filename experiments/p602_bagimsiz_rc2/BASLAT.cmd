@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P602_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P602_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P602 - P601 v0.2.0-rc.2 - Windows x64 Python 3.11 - cevrimdisi temiz kurulum.
echo 2497 cumle - 28450 konum - 99675 token - 51 parti - P601 ile tam karsilastirma. Egitim ve yayin yok.
"%P602_PYTHON%" -B -u -X utf8 -m experiments.p602_bagimsiz_rc2.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p602_bagimsiz_rc2\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
