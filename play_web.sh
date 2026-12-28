#!/usr/bin/env bash
# Serves the browser build on this computer only, then open http://localhost:8060
cd "$(dirname "$0")/build/web" && echo "Open http://localhost:8060  (Ctrl+C to stop)" && exec python3 -m http.server 8060 --bind 127.0.0.1
