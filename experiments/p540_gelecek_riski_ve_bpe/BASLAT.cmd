@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P540_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P540 - 1040 karar - K16.2 - 4 grup - 6981 koruma - erteleme ve BPE analizi - 295907 TRAIN - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P540_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P540_PYTHON%" -B -u -X utf8 -m experiments.p540_gelecek_riski_ve_bpe.run
set "P540_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p540_gelecek_riski_ve_bpe\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P540_EXIT%
