@echo off
rem Double-click to start the offline classroom demo. Calls the cross-platform launcher run.py.
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 run.py demo --foreground %*
) else (
  python run.py demo --foreground %*
)
if errorlevel 1 pause
