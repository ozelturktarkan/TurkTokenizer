@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "HF_HUB_OFFLINE=1"
set "TRANSFORMERS_OFFLINE=1"
set "P169_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P169_PYTHON%" goto missing
echo P169: TRAIN iyelik-belirtme icin iki tarafli tam yol kanit pilotu.
echo P162 onbellegi: 4081 TRAIN + 477 ayri belge ic dogrulama.
echo Dogru destek, ters destek ve kararsiz ornekler ayri raporlanir.
echo P21/P168 puanlari ve A2 degismez. 104 kontrol ve mevcut kazanimlar korunur.
echo CPU. Model egitimi, GPU, indirme, API ve yapay sure siniri yok.
"%P169_PYTHON%" -B -u experiments\p169_poss_acc_evidence\run.py %*
set "P169_EXIT=%ERRORLEVEL%"
echo Sonuc: experiments\p169_poss_acc_evidence\SONUC.md
echo Durum: experiments\p169_poss_acc_evidence\status.json
if not "%P169_EXIT%"=="0" echo HATA: LATEST_RUN.txt konumundaki run.log dosyasina bak.
goto finish
:missing
echo Yerel P145 Python bulunamadi; otomatik kurulum yapilmadi.
set "P169_EXIT=1"
:finish
if not defined P169_NO_PAUSE pause
exit /b %P169_EXIT%
