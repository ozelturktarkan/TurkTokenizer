@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "P196_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P196_PYTHON%" (
  echo P196 yerel Python ortami bulunamadi.
  exit /b 1
)
echo P196: Sifat-fiil kok secimi, tam yola ozel A2, 261 kontrol. P185 ile tam DEV. Yerel CPU.
"%P196_PYTHON%" -B -u -X utf8 -m experiments.p196_participle_root.run %*
set "P196_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P196_EXIT%
echo Durum ve sonuc: experiments\p196_participle_root\status.json ve SONUC.md
if not defined P196_NO_PAUSE pause
exit /b %P196_EXIT%
