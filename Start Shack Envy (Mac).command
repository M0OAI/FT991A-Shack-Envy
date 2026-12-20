#!/bin/bash
# Shack Envy: starts the helper (deck_server.py, plain Python 3, nothing to install) and opens the app in Chrome.
# The full app is only served to this Mac (http://localhost:8991). Phones on your Wi-Fi can use the remote
# (https://<this Mac>:8992) only after you switch it on in the app and they enter the PIN.
cd "$(dirname "$0")" || exit 1
PORT=8991
URL="http://localhost:$PORT/index.html"
PID=$(/usr/sbin/lsof -nP -tiTCP:$PORT -sTCP:LISTEN 2>/dev/null | head -1)
# an older version's simple server on the same port: replace it
if [ -n "$PID" ] && ps -p "$PID" -o command= | grep -q "http.server"; then kill "$PID" 2>/dev/null; sleep 1; PID=""; fi
if [ -z "$PID" ]; then
  if /usr/bin/python3 -c 'pass' >/dev/null 2>&1; then
    nohup /usr/bin/python3 deck_server.py > deck-server.log 2>&1 &
    for i in $(seq 1 30); do /usr/sbin/lsof -nP -iTCP:$PORT -sTCP:LISTEN >/dev/null 2>&1 && break; sleep 0.5; done
  else
    # no Python on this Mac: open the file directly (works, but no phone remote, and Chrome may ask for the radio port each time)
    URL="file://$(pwd)/index.html"
  fi
fi
if [ -d "/Applications/Google Chrome.app" ]; then open -a "Google Chrome" "$URL"
elif [ -d "/Applications/Microsoft Edge.app" ]; then open -a "Microsoft Edge" "$URL"
else osascript -e 'display dialog "Shack Envy needs Google Chrome or Microsoft Edge. Please install Chrome from google.com/chrome and run this again." buttons {"OK"}'; fi
osascript -e 'tell application "Terminal" to close (every window whose name contains "Start Shack Envy")' >/dev/null 2>&1 &
exit 0
