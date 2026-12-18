@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 goto python
py -3 -m src %*
exit /b %errorlevel%
:python
python -m src %*
