@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "P600_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P600_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P600 - Genel kapanis - P571 ve P597 genis - 28450 DEV ve P225 konumu.
echo 388 eski yanlis, 238 kazanim, 150 uyusmazlik. Yerel CPU. Egitim ve yayin yok.
"%P600_PYTHON%" -B -u -X utf8 -m experiments.p600_genel_kapanis.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p600_genel_kapanis\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
