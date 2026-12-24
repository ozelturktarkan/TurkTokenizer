@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P599_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P599_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P599 - P597 genis - 14 hakkinda - 44 aday ve yol - iyelik ve ilgec - 28450 DEV ve P225.
echo 22259 dogru, 4 kazanim, 21680 dizi, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P599_PYTHON%" -B -u -X utf8 -m experiments.p599_hakkinda_iyelik_ilgec.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p599_hakkinda_iyelik_ilgec\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
