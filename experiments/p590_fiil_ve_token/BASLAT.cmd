@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P590_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P590_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P590 - 13 fiil - 132 aday - morfoloji ve token dizisi - 28450 DEV ve P225.
echo 22224 dogru, 19 kazanim, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P590_PYTHON%" -B -u -X utf8 -m experiments.p590_fiil_ve_token.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p590_fiil_ve_token\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
