@echo off
rem Double-click to install AI Optimizer and open it. Calls the cross-platform launcher run.py.
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 run.py install %*
) else (
  python run.py install %*
)
if errorlevel 1 pause
