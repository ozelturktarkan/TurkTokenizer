@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P231_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P231: Grup kuralari cekilisinden sonra bagi. Yeni A2, bir hedef ve bes kontrol. Yerel CPU.
if not exist "%P231_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P231_PYTHON%" -B -u -X utf8 -m experiments.p231_group_draw.run %*
set "P231_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P231_EXIT%
echo Durum ve sonuc: experiments\p231_group_draw\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P231_EXIT%
