# Survive the Bebia

A first-person summer at bebia's house in a Georgian village. **Day 1 is playable from arrival to bedtime.** Godot 4.8, GDScript, Compatibility renderer.

**Play it in the browser: https://mariambuzaladze.github.io/survive-the-bebia/** (computer with keyboard and mouse; about 76 MB to download)

You are a student from Tbilisi, back at your grandmother's for the summer. Eat, run an errand, answer the neighbours' questions and try to find a phone signal, while bebia worries about food and sweaters.

## Set up after downloading
The game is made with the free [Godot 4.8](https://godotengine.org/download) (standard version, not .NET). Either open `project.godot` in your own copy of Godot and press F5, or, to use the scripts below on Linux, put the program at `tools/godot/Godot_v4.8-stable_linux.x86_64`. The first start takes a while because Godot imports all assets. The browser version also needs Godot's web export templates (Editor > Manage Export Templates).
`tools/` and the original downloads in `pipeline/source/` are not in the repository. They are only needed to regenerate the models (Blender) and to run the browser tests (Playwright with Chromium in `tools/chromium`).

## Play
- **Browser:** `./export_web.sh` once, then `./play_web.sh` and open http://localhost:8060
- **Desktop window:** `./play_desktop.sh`
- **Editor:** `./open_editor.sh`, then press F5 to play
- **After changing something:** `./export_web.sh` rebuilds the browser version

WASD walk, mouse look, Shift run, Space jump, E use, Esc pause, R keep walking hands-free, F3 performance numbers. The menu switches English / Georgian.

### Playing Day 1
The goal is always in the top left corner. **E** talks, uses and goes on in a conversation; answers are picked with **1–3** (or W/S and E). At the table **E** eats and **Space** gets up. The day saves itself at every new goal: "Continue the day" on the menu goes on from there. (In a browser, wait about 3 seconds after a new goal before closing the tab.)

### Playing on a laptop touchpad
Ubuntu switches the touchpad off while a key is held (Settings > Mouse & Touchpad > Touchpad > "Disable Touchpad While Typing"), so holding W blocks looking around. Use an external mouse, press **R** to walk hands-free, or turn that setting off.

## Where things are
| Folder | What |
|---|---|
| `scenes/` | `main` = `village` (the place) + `player` + `hud` |
| `content/dialogue/day1.json` | everything people say on Day 1, English and Georgian |
| `content/characters.json` | names, name colours, walking speed, how things are held |
| `scripts/game` | `day1.gd` what happens on Day 1; `dialogue.gd` conversations; `game.gd` memory, clock, goal, save |
| `scripts/characters` | what every person can do: walk, open doors, look at you, gesture, hold things |
| `scripts/ui` | goal, clock, menu, end card (`hud.gd`) and conversations (`dialogue_box.gd`) |
| `scripts/player` | movement and camera |
| `scripts/interaction` | reusable "look and press E" system, doors |
| `scripts/world` | radio, ambience, shared-material import |
| `content/strings.csv` | every line of text, English and Georgian |
| `assets/materials` | shared materials: edit one, every model using it changes |
| `pipeline/` | scripts that generate models and the first version of the scenes |
| `tests/` | automated browser playtest and benchmarks |
| `tools/` | Godot, Blender, test Chromium (not for git) |
| `docs/ASSETS.md` | sources and licences |

## Change what people say
Open `content/dialogue/day1.json`. Every line has `"who"`, `"ka"` and `"en"`. Optional: `"face"` (happy, warm, stern, shocked, sad, curious), `"anim"` (a gesture), `"if"` (only when something was remembered), `"choices"` (answers) and `"set"` (remember something). A name used in one place is enough: rename people in `content/characters.json`.
The memory works with plain words: an answer with `"set": ["refused_food"]` can be mentioned hours later by a line with `"if": "refused_food"`.

## Change or add a person
Looks: `pipeline/blender/characters.py` (body, clothes) and `anims.py` (movements), then `pipeline/characters.sh bebia`. Where people stand: the `Places` markers in `scenes/village.tscn`. What they do: `scripts/game/day1.gd`.

## Add something the player can use
Add an `Interactable` node with a `CollisionShape3D` child. Set `prompt_key` and, for a simple line of text, `message_key`; put both in `content/strings.csv`. For behaviour, connect its `interacted` signal.

## Where to change the environment
House shell and room walls: `pipeline/blender/house.py`. Kitchen furniture: `interior.py`. Living room, bedroom, pantry: `rooms.py`. Neighbours and road life: `village.py`. Placement of props, doors, lamps and interactions: `pipeline/godot/build_scene.gd`.

## Careful
`pipeline/rebuild.sh` regenerates `scenes/*.tscn` and `assets/materials` and **overwrites edits made in the editor**. Once you start arranging things by hand, don't run it; ask for changes to be made in the scene instead.

## Tests
`node tests/browser_test.mjs story` plays the whole of Day 1 with keyboard and mouse. `STYLE=stubborn` refuses everything, `CHAPTER=errand STOP=signal` plays one part, `HEADLESS=1` runs without a window. `continue` tests pausing and saving. Others: `play`, `look`, `rooms`, `audio`, `bench`, `unlocked`, and `node tests/firefox_bench.mjs`

## Licences
Sources and licences of all assets: `docs/ASSETS.md`. Licence of the Godot engine, which is part of the browser version: `docs/GODOT_LICENSE.txt`.
