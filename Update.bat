@echo off
rem Double-click to update AI Optimizer in this folder (keeps your data, packages and extension connection).
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 run.py update %*
) else (
  python run.py update %*
)
if errorlevel 1 pause
