@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P233_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P233: Ulke gruplari ve sonraki cumlede yari final kurasi. Yeni A2, bir hedef, yedi kontrol. Yerel CPU.
if not exist "%P233_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P233_PYTHON%" -B -u -X utf8 -m experiments.p233_semifinal_draw.run %*
set "P233_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P233_EXIT%
echo Durum ve sonuc: experiments\p233_semifinal_draw\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P233_EXIT%
