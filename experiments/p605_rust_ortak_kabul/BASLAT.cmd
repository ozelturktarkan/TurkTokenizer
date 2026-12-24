@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "P605_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P605_PYTHON%" (
  echo P145 yerel Python bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
if exist "%USERPROFILE%\.cargo\bin\rustc.exe" set "PATH=%USERPROFILE%\.cargo\bin;%PATH%"
echo P605 - Rust P564-P568 ortak kabul - P571 karsilastirmasi.
echo 2497 cumle - 28450 konum - 22021 dogru - 27 engel - 489 tarihsel eslesme. Egitim ve yayin yok.
"%P605_PYTHON%" -B -u -X utf8 -m experiments.p605_rust_ortak_kabul.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p605_rust_ortak_kabul\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
