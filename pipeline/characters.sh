#!/usr/bin/env bash
# Rebuilds the people (all, or the names you give). Needs tools/mpfb (see docs/ASSETS.md).
cd "$(dirname "$0")/.."; export BLENDER_USER_RESOURCES="$PWD/tools/mpfb/blender_user"
for w in ${@:-bebia tsiala eteri nodari}; do ./tools/blender/blender -b --python-exit-code 1 --python pipeline/blender/characters.py -- $w > "${LOGDIR:-/tmp}/char_$w.log" 2>&1 || echo "FAILED $w" & done; wait
