@echo off
cd /d "%~dp0"
if not exist "..\logs" mkdir "..\logs"

set PYTHONIOENCODING=utf-8
python blog_weekly_cleanup.py
exit /b %ERRORLEVEL%
