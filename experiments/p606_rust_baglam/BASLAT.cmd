@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "P606_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P606_PYTHON%" (
  echo P145 yerel Python bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
if exist "%USERPROFILE%\.cargo\bin\rustc.exe" set "PATH=%USERPROFILE%\.cargo\bin;%PATH%"
echo P606 - Rust P601 - 21 baglam adimi - 99675 token kimligi.
echo 2497 cumle - 28450 konum - 238 kazanim - 22259 dogru - 21680 dogru dizi. Egitim ve yayin yok.
"%P606_PYTHON%" -B -u -X utf8 -m experiments.p606_rust_baglam.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p606_rust_baglam\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
