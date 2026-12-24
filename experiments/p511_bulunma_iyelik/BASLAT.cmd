@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P511_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
echo P511 - 19 + 212 TRAIN - bulunma, iyelik ve 69 koruma - yalniz yerel - egitim yok. Yerel CPU.
if not exist "%P511_PYTHON%" (
  echo Projenin yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%P511_PYTHON%" -B -u -X utf8 -m experiments.p511_bulunma_iyelik.run
set "P511_EXIT=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p511_bulunma_iyelik\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %P511_EXIT%
