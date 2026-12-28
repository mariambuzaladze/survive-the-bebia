#!/usr/bin/env bash
# Builds the browser version into build/web
set -e; cd "$(dirname "$0")"; mkdir -p build/web; touch build/.gdignore
./tools/godot/Godot_v4.8-stable_linux.x86_64 --headless --path . --export-release Web build/web/index.html
du -sh build/web
