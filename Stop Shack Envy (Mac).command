#!/bin/bash
# Stops the Shack Envy helper (the app and the phone remote stop working until you start it again).
PIDS=$(/usr/sbin/lsof -nP -tiTCP:8991 -sTCP:LISTEN 2>/dev/null)
[ -n "$PIDS" ] && kill $PIDS 2>/dev/null && echo "Shack Envy stopped." || echo "Shack Envy wasn't running."
sleep 1
osascript -e 'tell application "Terminal" to close (every window whose name contains "Stop Shack Envy")' >/dev/null 2>&1 &
exit 0
