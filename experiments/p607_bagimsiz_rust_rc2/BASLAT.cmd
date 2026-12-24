@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "P607_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P607_PYTHON%" (
  echo P145 yerel Python bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
if exist "%USERPROFILE%\.cargo\bin\rustc.exe" set "PATH=%USERPROFILE%\.cargo\bin;%PATH%"
echo P607 - v0.2.0-rc.2 Rust Windows x64 - ZIP ve temiz kurulum - 99675 token kimligi.
echo 2497 cumle - 28450 konum - 238 kazanim - 22259 dogru - 21680 dogru dizi. Egitim ve yayin yok.
"%P607_PYTHON%" -B -u -X utf8 -m experiments.p607_bagimsiz_rust_rc2.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p607_bagimsiz_rust_rc2\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
