@echo off
setlocal
chcp 65001 >nul
set "TT=%~dp0bin\turktokenizer.exe"
"%TT%" --verify || goto error
echo.
echo TurkTokenizer - Rust v0.2.0-rc.2
echo Çocuklar sessizce geldiler.
"%TT%" encode "Çocuklar sessizce geldiler." || goto error
echo.
echo README.md dosyasinda kullanim ornekleri var.
if "%~1"=="" pause
exit /b 0
:error
echo Paket denetimi veya kodlama basarisiz.
if "%~1"=="" pause
exit /b 1
