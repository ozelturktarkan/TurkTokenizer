@echo off
setlocal
cd /d "%~dp0..\.." || exit /b 1
set "PYTHONUTF8=1"
set "P604_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P604_PYTHON%" (
  echo P145 yerel Python bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
if exist "%USERPROFILE%\.cargo\bin\rustc.exe" set "PATH=%USERPROFILE%\.cargo\bin;%PATH%"
echo P604 - P185, P561-A ve P561-B - uc Rust kolu ve kendi A2 kapilari.
echo 2497 cumle - 28450 konum - P563 ile ayri karsilastirma. Egitim ve yayin yok.
"%P604_PYTHON%" -B -u -X utf8 -m experiments.p604_rust_uc_kol.run
set "CODE=%ERRORLEVEL%"
echo Durum ve sonuc: experiments\p604_rust_uc_kol\status.json ve SONUC.md
if "%~1"=="" pause
exit /b %CODE%
