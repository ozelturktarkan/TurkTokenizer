@echo off
setlocal
cd /d "%~dp0"
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONUTF8=1"
set "P132_PY=V:\TurkTokenizer\Deneyler\hf-runtime-v1\venv\Scripts\python.exe"
if not exist "%P132_PY%" (
  echo Python bulunamadi: "%P132_PY%"
  pause
  exit /b 1
)
"%P132_PY%" -B -X utf8 "%~dp0scripts\run.py" %*
set "P132_EXIT=%ERRORLEVEL%"
echo.
echo P132 cikis kodu: %P132_EXIT%
if "%~1"=="" pause
if not "%P132_EXIT%"=="0" pause
exit /b %P132_EXIT%
