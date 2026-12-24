@echo off
setlocal
cd /d "%~dp0"
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONUTF8=1"
set "P136_PY=V:\TurkTokenizer\Deneyler\hf-runtime-v1\venv\Scripts\python.exe"
if not exist "%P136_PY%" (
  echo HATA: Python bulunamadi: "%P136_PY%"
  pause
  exit /b 1
)
echo P136 - SF / P0G0 - 1024 kayit - 2112 model cagrisi - EGITIM YOK
if "%~1"=="" (
  "%P136_PY%" -B -u -X utf8 "%~dp0scripts\run.py" --infer
) else (
  "%P136_PY%" -B -u -X utf8 "%~dp0scripts\run.py" %*
)
set "P136_EXIT=%ERRORLEVEL%"
echo.
echo P136 cikis kodu: %P136_EXIT%
echo Pencere acik tutuluyor. Hata varsa yukaridaki mesaji ve logs\console.log dosyasini ilet.
pause
exit /b %P136_EXIT%
