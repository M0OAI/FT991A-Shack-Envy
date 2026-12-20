@echo off
rem Shack Envy: starts the helper and opens the app in Chrome (or Edge).
rem With Python installed you also get the phone remote; without it the app still works on this PC.
cd /d "%~dp0"
set "PYEXE="
py -3 -c "pass" >nul 2>nul && set "PYEXE=py -3"
if not defined PYEXE python -c "import sys; sys.exit(0 if sys.version_info[0]==3 else 1)" >nul 2>nul && set "PYEXE=python"
if defined PYEXE (start "Shack Envy server - keep this window open" %PYEXE% deck_server.py) else (start "Shack Envy server - keep this window open" powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0serve.ps1")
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
