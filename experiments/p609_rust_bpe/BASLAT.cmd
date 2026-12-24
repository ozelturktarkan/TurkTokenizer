@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0..\.." || exit /b 1
set "PY=%CD%\experiments\p145_ufakzeka\.venv\Scripts\python.exe"
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "CUBLAS_WORKSPACE_CONFIG=:4096:8"
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "HF_HUB_OFFLINE=1"
set "TRANSFORMERS_OFFLINE=1"
set "HF_HUB_DISABLE_TELEMETRY=1"
echo P609 - TurkTokenizer v0.2.0-rc.2 Rust ve BPE - yerel CUDA
echo P200 - 3072 TRAIN, 512 DEV, 512 haber - gercek token dizileri
echo P129 - 7200 egitim ve 4800 soru - 3 tohum - Qwen3 LoRA
echo Rust modeli sabit. Kapali TEST, ag ve yayin yok.
if not exist "%PY%" (
  echo P145 yerel Python ortami bulunamadi.
  if "%~1"=="" pause
  exit /b 1
)
"%PY%" -I -B -u -X utf8 "%~dp0run.py" %*
set "RESULT=%ERRORLEVEL%"
if /i "%~1"=="--check" exit /b %RESULT%
echo Durum ve sonuc: experiments\p609_rust_bpe\status.json ve SONUC.md
if not "%RESULT%"=="0" echo Kesintiden sonra ayni BASLAT.cmd dosyasini kullanin.
pause
exit /b %RESULT%
