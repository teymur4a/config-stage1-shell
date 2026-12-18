@echo off
cd /d "%~dp0"
call run.bat --vfs examples/min.json --script examples/config.txt
call run.bat --vfs examples/min.json --script examples/missing.txt
call run.bat --vfs examples/min.json --script examples/vfs.txt
call run.bat --vfs examples/files.json --script examples/vfs.txt
call run.bat --vfs examples/deep.json --script examples/vfs.txt
call run.bat --vfs examples/min.json --script examples/exit.txt
