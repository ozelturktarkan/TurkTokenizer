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
set "P166_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P166_PYTHON%" goto missing
echo P166: Dar ADJ-NOUN yerel-puan kurali, yeni modele ozel A2.
echo Iki radikal hedefi, 59 ADJ, 45 NOUN ve tam mevcut DEV gerileme denetimi.
echo CPU. Noral egitim, indirme, API veya yapay sure siniri yok. P21 korunur.
"%P166_PYTHON%" -B -u experiments\p166_pair_local\run.py %*
set "P166_EXIT=%ERRORLEVEL%"
echo Sonuc: experiments\p166_pair_local\SONUC.md
echo Durum: experiments\p166_pair_local\status.json
if not "%P166_EXIT%"=="0" echo HATA: LATEST_RUN.txt konumundaki run.log dosyasini kontrol et.
goto finish
:missing
echo Yerel P145 Python bulunamadi; otomatik kurulum yapilmadi.
set "P166_EXIT=1"
:finish
if not defined P166_NO_PAUSE pause
exit /b %P166_EXIT%
