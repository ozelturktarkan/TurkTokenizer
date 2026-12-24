@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P187_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P187_PYTHON%" (
  echo P187 yerel Python ortami bulunamadi.
  exit /b 1
)
echo P187: Dogrudan cogul tamlayan, A3 secimi ve ayri A2 kalibrasyonu.
echo 13 yanlis kabul, 5 BPE ve 3 korunacak kazanim. Yerel CPU.
"%P187_PYTHON%" -B -u -X utf8 -m experiments.p187_direct_owner.run %*
set "P187_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P187_EXIT%
echo Durum ve sonuc: experiments\p187_direct_owner\status.json ve SONUC.md
if not defined P187_NO_PAUSE pause
exit /b %P187_EXIT%
