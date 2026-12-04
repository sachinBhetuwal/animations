@echo off
rem Pipeline CLI. .cmd files are not affected by PowerShell's execution policy.
set "PYTHONPATH=%~dp0;%PYTHONPATH%"
"%~dp0.venv\Scripts\python.exe" -m kit.cli %*
