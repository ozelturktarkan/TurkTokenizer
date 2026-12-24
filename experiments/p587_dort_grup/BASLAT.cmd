@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P587_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P587_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P587 - 147 konum - 4 grup - 98 ayri A1 eksigi - ne alaka - 28450 DEV ve P225.
echo 22164 dogru, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P587_PYTHON%" -B -u -X utf8 -m experiments.p587_dort_grup.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p587_dort_grup\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
