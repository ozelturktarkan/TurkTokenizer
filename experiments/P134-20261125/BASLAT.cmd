@echo off
setlocal
cd /d "%~dp0"
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONUTF8=1"
set "P134_PY=V:\TurkTokenizer\Deneyler\hf-runtime-v1\venv\Scripts\python.exe"
if not exist "%P134_PY%" (
  echo HATA: Python bulunamadi: "%P134_PY%"
  pause
  exit /b 1
)
echo P134 - SF / K / U - 416 soru - 1344 model cagrisi - EGITIM YOK
if "%~1"=="" (
  "%P134_PY%" -B -u -X utf8 "%~dp0scripts\run.py" --infer
) else (
  "%P134_PY%" -B -u -X utf8 "%~dp0scripts\run.py" %*
)
set "P134_EXIT=%ERRORLEVEL%"
echo.
echo P134 cikis kodu: %P134_EXIT%
echo Pencere acik tutuluyor. Hata varsa yukaridaki mesaji ve logs\console.log dosyasini ilet.
pause
exit /b %P134_EXIT%
