@echo off
setlocal
cd /d "%~dp0"
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONUTF8=1"
set "P138_PY=V:\TurkTokenizer\Deneyler\hf-runtime-v1\venv\Scripts\python.exe"
if not exist "%P138_PY%" (
  echo HATA: Python bulunamadi: "%P138_PY%"
  pause
  exit /b 1
)
echo P138 - SF / P0G0 - 8 arsiv kontrolu + 24 karma girdi - 32 model cagrisi - EGITIM YOK
if "%~1"=="" (
  "%P138_PY%" -B -u -X utf8 "%~dp0scripts\run.py" --infer
) else (
  "%P138_PY%" -B -u -X utf8 "%~dp0scripts\run.py" %*
)
set "P138_EXIT=%ERRORLEVEL%"
echo.
echo P138 cikis kodu: %P138_EXIT%
echo Pencere acik tutuluyor. Hata varsa yukaridaki mesaji ve logs\console.log dosyasini ilet.
pause
exit /b %P138_EXIT%
