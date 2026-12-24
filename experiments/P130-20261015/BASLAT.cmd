@echo off
setlocal
"V:\TurkTokenizer\Deneyler\hf-runtime-v1\venv\Scripts\python.exe" -B -X utf8 "%~dp0scripts\run.py" %*
exit /b %errorlevel%
