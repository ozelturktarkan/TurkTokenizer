@echo off
call "%~dp0BASLAT.cmd" --check
exit /b %ERRORLEVEL%
