@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P585_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P585_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P585 - 114 konum - 22 ikili ve 92 coklu - 13374 esitlik - dar ve genis - 28450 DEV ve P225.
echo 22142 dogru, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P585_PYTHON%" -B -u -X utf8 -m experiments.p585_esit_liderler.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p585_esit_liderler\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
