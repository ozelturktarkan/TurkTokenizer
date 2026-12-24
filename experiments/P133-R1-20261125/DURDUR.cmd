@echo off
setlocal
cd /d "%~dp0"
"V:\TurkTokenizer\Deneyler\hf-runtime-v1\venv\Scripts\python.exe" -B -X utf8 "%~dp0scripts\run.py" --stop
set "P133_EXIT=%ERRORLEVEL%"
pause
exit /b %P133_EXIT%
