@echo off
setlocal
cd /d "%~dp0"
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONUTF8=1"
set "P135_PY=V:\TurkTokenizer\Deneyler\hf-runtime-v1\venv\Scripts\python.exe"
if not exist "%P135_PY%" (
  echo HATA: Python bulunamadi: "%P135_PY%"
  pause
  exit /b 1
)
echo P135 - SF / P0 / G0 / P0G0 - 256 kayit - 816 model cagrisi - EGITIM YOK
if "%~1"=="" (
  "%P135_PY%" -B -u -X utf8 "%~dp0scripts\run.py" --infer
) else (
  "%P135_PY%" -B -u -X utf8 "%~dp0scripts\run.py" %*
)
set "P135_EXIT=%ERRORLEVEL%"
echo.
echo P135 cikis kodu: %P135_EXIT%
echo Pencere acik tutuluyor. Hata varsa yukaridaki mesaji ve logs\console.log dosyasini ilet.
pause
exit /b %P135_EXIT%
