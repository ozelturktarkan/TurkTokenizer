@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P592_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P592_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P592 - 64 konum - 4 grup - 393 aday - kaynak denetimi - 28450 DEV ve P225.
echo 22238 dogru, 12 kazanim, 21663 dizi, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P592_PYTHON%" -B -u -X utf8 -m experiments.p592_dort_grup_kaynak.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p592_dort_grup_kaynak\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
