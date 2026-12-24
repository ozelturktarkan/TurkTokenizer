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
set "P168_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P168_PYTHON%" goto missing
echo P168: Isim siralamasinda yerel ADJ mudahalesine dar engel.
echo Tilki hedefi, 104 kontrol, iki radikal ve tam CALIB/DEV karsilastirmasi.
echo Yeni A3'e ozel tek A2 kalibrasyonu. Degismeyen puanlarda P21 kapisi korunur.
echo CPU. Noral egitim, indirme, API veya yapay sure siniri yok.
"%P168_PYTHON%" -B -u experiments\p168_noun_guard\run.py %*
set "P168_EXIT=%ERRORLEVEL%"
echo Sonuc: experiments\p168_noun_guard\SONUC.md
echo Durum: experiments\p168_noun_guard\status.json
if not "%P168_EXIT%"=="0" echo HATA: LATEST_RUN.txt konumundaki run.log dosyasina bak.
goto finish
:missing
echo Yerel P145 Python bulunamadi; otomatik kurulum yapilmadi.
set "P168_EXIT=1"
:finish
if not defined P168_NO_PAUSE pause
exit /b %P168_EXIT%
