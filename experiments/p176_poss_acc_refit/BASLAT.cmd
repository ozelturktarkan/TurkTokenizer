@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "P176_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if exist "%P176_PYTHON%" goto run
echo Yerel Python bulunamadi.
set "P176_EXIT=1"
goto finish
:run
echo P176: Temiz TRAIN ile sifirdan iyelik-belirtme A3 ve yeni A2. Yerel CPU.
"%P176_PYTHON%" -B -u experiments\p176_poss_acc_refit\run.py %*
set "P176_EXIT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %P176_EXIT%
echo Sonuc: experiments\p176_poss_acc_refit\SONUC.md
echo Durum: experiments\p176_poss_acc_refit\status.json
:finish
if not defined P176_NO_PAUSE pause
exit /b %P176_EXIT%
