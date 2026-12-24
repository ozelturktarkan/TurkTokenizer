@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "HF_HUB_OFFLINE=1"
set "TRANSFORMERS_OFFLINE=1"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "P167_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P167_PYTHON%" goto missing
echo P167: A3 puanlari ayniysa P21 kapisi, degismisse modele ozel P166 A2.
echo 104 kontrol, iki radikal, alti kabul kaybi ve tam CALIB/DEV denetimi.
echo CPU. Yeni egitim, indirme, API veya yapay sure siniri yok. P21 korunur.
"%P167_PYTHON%" -B -u experiments\p167_scoped_a2\run.py %*
set "P167_EXIT=%ERRORLEVEL%"
echo Sonuc: experiments\p167_scoped_a2\SONUC.md
echo Durum: experiments\p167_scoped_a2\status.json
if not "%P167_EXIT%"=="0" echo HATA: LATEST_RUN.txt konumundaki run.log dosyasina bak.
goto finish
:missing
echo Yerel P145 Python bulunamadi; otomatik kurulum yapilmadi.
set "P167_EXIT=1"
:finish
if not defined P167_NO_PAUSE pause
exit /b %P167_EXIT%
