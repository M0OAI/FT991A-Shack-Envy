#!/bin/sh
# Shack Envy: starts the helper (plain Python 3) and opens the app in Chrome/Chromium.
cd "$(dirname "$0")" || exit 1
PORT=8991
if ! (command -v ss >/dev/null && ss -ltn | grep -q ":$PORT "); then (python3 deck_server.py > deck-server.log 2>&1 &); sleep 2; fi
for b in google-chrome chromium chromium-browser microsoft-edge; do command -v $b >/dev/null && exec $b "http://localhost:$PORT/index.html"; done
echo "Open http://localhost:$PORT/index.html in Chrome or Edge."
