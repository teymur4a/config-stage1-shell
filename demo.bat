@echo off
cd /d "%~dp0"
call run.bat --vfs examples/min.json --script examples/config.txt
call run.bat --vfs examples/min.json --script examples/missing.txt
