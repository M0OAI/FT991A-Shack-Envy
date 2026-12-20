@echo off
rem Shack Envy: starts the helper (deck_server.py, needs Python 3) and opens the app in Chrome or Edge.
cd /d "%~dp0"
set "PYEXE="
py -3 -c "pass" >nul 2>nul && set "PYEXE=py -3"
if not defined PYEXE python -c "import sys; sys.exit(0 if sys.version_info[0]==3 else 1)" >nul 2>nul && set "PYEXE=python"
if defined PYEXE goto run
echo.
echo  Shack Envy needs Python 3 on Windows.
echo.
echo  1. Install it free from https://www.python.org/downloads/
echo     On the installer's first screen, tick "Add python.exe to PATH".
echo  2. Then double-click "Start Shack Envy (Windows).bat" again.
echo.
pause
goto :eof
:run
start "Shack Envy server - keep this window open" %PYEXE% deck_server.py
timeout /t 3 /nobreak >nul
set "URL=http://localhost:8991/index.html"
set "CH="
if exist "%LocalAppData%\Google\Chrome\Application\chrome.exe" set "CH=%LocalAppData%\Google\Chrome\Application\chrome.exe"
if exist "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" set "CH=%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" set "CH=%ProgramFiles%\Google\Chrome\Application\chrome.exe"
if defined CH goto chrome
start "" msedge "%URL%"
goto :eof
:chrome
start "" "%CH%" "%URL%"
