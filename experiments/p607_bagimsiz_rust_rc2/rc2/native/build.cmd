@echo off
setlocal
cd /d "%~dp0src\engine" || exit /b 1
if not exist "%~dp0out" mkdir "%~dp0out"
rustc lib.rs --edition=2021 --crate-name turktokenizer --target x86_64-pc-windows-msvc --cfg lookup_index --cfg suffix_plan --cfg allowed_rules --cfg transition_keys -C panic=abort -C opt-level=2 -C codegen-units=8 -C target-feature=+crt-static -C debuginfo=0 -C strip=debuginfo -o "%~dp0out\turktokenizer.exe"
exit /b %ERRORLEVEL%
