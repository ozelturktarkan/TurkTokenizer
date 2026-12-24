@echo off
setlocal
cd /d "%~dp0"
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONUTF8=1"
set "P139_PY=V:\TurkTokenizer\Deneyler\hf-runtime-v1\venv\Scripts\python.exe"
if not exist "%P139_PY%" (
  echo HATA: Python bulunamadi: "%P139_PY%"
  pause
  exit /b 1
)
echo P139 - SF / P0G0 - 12 yeni soru - 12 arsiv sonucu kayittan okunur - EGITIM YOK
if "%~1"=="" (
  "%P139_PY%" -B -u -X utf8 "%~dp0scripts\run.py" --infer
) else (
  "%P139_PY%" -B -u -X utf8 "%~dp0scripts\run.py" %*
)
set "P139_EXIT=%ERRORLEVEL%"
echo.
echo P139 cikis kodu: %P139_EXIT%
echo Pencere acik tutuluyor. Hata varsa yukaridaki mesaji ve logs\console.log dosyasini ilet.
pause
exit /b %P139_EXIT%
