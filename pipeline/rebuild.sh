#!/usr/bin/env bash
# Rebuilds Godot materials + scenes from the generated assets. Overwrites scenes/*.tscn and assets/materials.
set -e; cd "$(dirname "$0")/.."
G=(./tools/godot/Godot_v4.8-stable_linux.x86_64 --headless --path .)
[ -f project.godot ] || echo 'config_version=5' > project.godot
"${G[@]}" --script res://pipeline/godot/setup_project.gd
for f in assets/textures/*_n.jpg; do [ -f "$f.import" ] || printf '[remap]\n\nimporter="texture"\n\n[params]\n\ncompress/mode=2\ncompress/normal_map=1\nmipmaps/generate=true\n' > "$f.import"; done
[ -f assets/sky/summer_sky.png.import ] || printf '[remap]\n\nimporter="texture"\n\n[params]\n\ncompress/mode=0\nmipmaps/generate=false\n' > assets/sky/summer_sky.png.import
"${G[@]}" --import
"${G[@]}" --script res://pipeline/godot/build_materials.gd
rm -f .godot/imported/*.glb-*          # second pass links models to the shared materials
"${G[@]}" --import
# needs a real renderer: headless mode silently drops MultiMesh data (grass, trees)
# (run as a scene, not with --script, so that the Game and Dialogue autoloads exist)
timeout 90 ./tools/godot/Godot_v4.8-stable_linux.x86_64 --path . --resolution 320x200 res://pipeline/godot/build_scene.tscn
