@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "P180_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
"%P180_PYTHON%" -B -X utf8 -m experiments.p180_bulk_admission.run
if errorlevel 1 exit /b %ERRORLEVEL%
"%P180_PYTHON%" -B -X utf8 -m experiments.p180_bulk_admission.check
exit /b %ERRORLEVEL%
