@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P581_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P581_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P581 - 10 konum - 8 kazanim - 2 kayip - insan kaynaklari ayri kontrol - 28450 DEV ve P225.
echo 22070 dogru, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P581_PYTHON%" -B -u -X utf8 -m experiments.p581_yuklem_ve_kosul.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p581_yuklem_ve_kosul\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
