@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "P191_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P191_PYTHON%" (
  echo P191 yerel Python ortami bulunamadi.
  exit /b 1
)
echo P191: P185 tabanli ad-soyad secimi ve yeni A2. 9 cift + Karanfil, ayri CALIB ve tum DEV. Yerel CPU.
"%P191_PYTHON%" -B -u -X utf8 -m experiments.p191_person_pair.run %*
set "P191_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P191_EXIT%
echo Durum ve sonuc: experiments\p191_person_pair\status.json ve SONUC.md
if not defined P191_NO_PAUSE pause
exit /b %P191_EXIT%
