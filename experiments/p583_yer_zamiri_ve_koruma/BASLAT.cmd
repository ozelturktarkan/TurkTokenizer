@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P583_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P583_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P583 - 27 konum - 12 ek kazanim - 15 kayip - yer zamiri - 28450 DEV ve P225.
echo 22100 dogru, 27 engel ve 489 tarihsel eslesme. Yerel CPU. Egitim ve yayin yok.
"%P583_PYTHON%" -B -u -X utf8 -m experiments.p583_yer_zamiri_ve_koruma.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p583_yer_zamiri_ve_koruma\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
