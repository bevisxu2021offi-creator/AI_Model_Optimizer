@echo off
rem Double-click to start AI Optimizer. Calls the cross-platform launcher run.py.
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 run.py start --foreground %*
) else (
  python run.py start --foreground %*
)
if errorlevel 1 pause
