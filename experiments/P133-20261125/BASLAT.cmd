@echo off
setlocal
cd /d "%~dp0"
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONUTF8=1"
set "P133_PY=V:\TurkTokenizer\Deneyler\hf-runtime-v1\venv\Scripts\python.exe"
if not exist "%P133_PY%" (
  echo Python bulunamadi: "%P133_PY%"
  pause
  exit /b 1
)
"%P133_PY%" -B -X utf8 "%~dp0scripts\run.py" %*
set "P133_EXIT=%ERRORLEVEL%"
echo.
echo P133 cikis kodu: %P133_EXIT%
if "%~1"=="" pause
if not "%P133_EXIT%"=="0" pause
exit /b %P133_EXIT%
