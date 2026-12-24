@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P175_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if exist "%P175_PYTHON%" goto run
echo Yerel pilot Python'u bulunamadi.
set "P175_EXIT=1"
goto finish
:run
echo P175: Bagli tamlayan icin A3 ve modele ozel A2. Yerel CPU.
"%P175_PYTHON%" -B -u experiments\p175_bound_genitive\run.py %*
set "P175_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P175_EXIT%
echo Rapor: experiments\p175_bound_genitive\SONUC.md
echo Durum: experiments\p175_bound_genitive\status.json
:finish
if not defined P175_NO_PAUSE pause
exit /b %P175_EXIT%
