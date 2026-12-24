@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P537_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P537 - 28 konum - 4 grup - 6918 koruma - 16 ek kazanim - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P537_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P537_PYTHON%" -B -u -X utf8 -m experiments.p537_kok_siniri_ve_ek_fiil.run
set "P537_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p537_kok_siniri_ve_ek_fiil\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P537_EXIT%
