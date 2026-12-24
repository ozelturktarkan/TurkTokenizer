@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "HF_HUB_OFFLINE=1"
set "TRANSFORMERS_OFFLINE=1"
set "P165_PYTHON=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
if not exist "%P165_PYTHON%" goto missing
echo P165: En iyi epoch 4 ve yalniz 24 agirligi duzenlenmis kopyasi.
echo A3 yeniden egitilmez. Iki kola AYRI A2, ayni CALIB ve DEV uygulanir.
echo Indirme, API veya sure siniri yok. GPU ayirma siniri 4 GiB.
"%P165_PYTHON%" -B -u experiments\p165_weight_edit\run.py %*
set "P165_EXIT=%ERRORLEVEL%"
echo Sonuc: experiments\p165_weight_edit\SONUC.md
goto finish
:missing
echo Yerel P145 Python bulunamadi; otomatik kurulum yapilmadi.
set "P165_EXIT=1"
:finish
if not defined P165_NO_PAUSE pause
exit /b %P165_EXIT%
