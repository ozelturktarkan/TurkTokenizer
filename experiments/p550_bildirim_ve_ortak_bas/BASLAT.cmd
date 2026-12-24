@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "P550_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P550_PYTHON%" (
  echo Yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
echo P550 - 10 konum - 3 kayip - 5 firsat - 2 kazanim - 137 koruma - 515 panel - 489 koruma. Yerel CPU, egitim yok.
"%P550_PYTHON%" -B -u -X utf8 -m experiments.p550_bildirim_ve_ortak_bas.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p550_bildirim_ve_ortak_bas\status.json ve SONUC.md ve ETIKETLER.md
if "%~1"=="" pause
exit /b %CODE%
