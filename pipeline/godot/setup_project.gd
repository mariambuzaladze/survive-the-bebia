extends SceneTree
## Writes project.godot (settings + input map). Run once; afterwards use Project Settings in the editor.
func key(code: Key) -> InputEventKey:
	var e := InputEventKey.new(); e.physical_keycode = code; return e
func pad(b: JoyButton) -> InputEventJoypadButton:
	var e := InputEventJoypadButton.new(); e.button_index = b; return e
func axis(a: JoyAxis, v: float) -> InputEventJoypadMotion:
	var e := InputEventJoypadMotion.new(); e.axis = a; e.axis_value = v; return e
func _init() -> void:
	var s := {
		"application/config/name": "Survive the Bebia",
		"application/run/main_scene": "res://scenes/main.tscn",
		"application/boot_splash/bg_color": Color(0.16, 0.2, 0.13),
		"application/boot_splash/show_image": false,
		"display/window/size/viewport_width": 1280, "display/window/size/viewport_height": 720,
		"display/window/stretch/mode": "canvas_items", "display/window/stretch/aspect": "expand",
		"rendering/renderer/rendering_method": "gl_compatibility", "rendering/renderer/rendering_method.mobile": "gl_compatibility",
		"rendering/textures/vram_compression/import_etc2_astc": true, "rendering/textures/vram_compression/import_s3tc_bptc": true,
		"rendering/anti_aliasing/quality/msaa_3d": 1, "rendering/textures/default_filters/anisotropic_filtering_level": 2,
		"rendering/lights_and_shadows/directional_shadow/size": 4096, "rendering/lights_and_shadows/directional_shadow/size.mobile": 2048,
		"rendering/lights_and_shadows/directional_shadow/soft_shadow_filter_quality": 2, "rendering/lights_and_shadows/directional_shadow/soft_shadow_filter_quality.mobile": 0,
		"layer_names/3d_physics/layer_1": "world", "layer_names/3d_physics/layer_2": "player", "layer_names/3d_physics/layer_3": "interactable",
		"internationalization/locale/translations": PackedStringArray(["res://content/strings.en.translation", "res://content/strings.ka.translation"]),
		"internationalization/locale/fallback": "en",
		"gui/theme/custom_font": "res://assets/fonts/ui_font.tres",
		"autoload/Game": "*res://scripts/game/game.gd", "autoload/Dialogue": "*res://scripts/game/dialogue.gd",
		"layer_names/3d_physics/layer_4": "people", "navigation/3d/default_cell_size": 0.08, "navigation/3d/default_cell_height": 0.08, "navigation/3d/merge_rasterizer_cell_scale": 0.2,
		"importer_defaults/scene": {"import_script/path": "res://scripts/world/shared_materials_import.gd", "meshes/generate_lods": true, "meshes/create_shadow_meshes": true, "meshes/light_baking": 0},
		"importer_defaults/texture": {"compress/mode": 2, "mipmaps/generate": true},
	}
	for k in s: ProjectSettings.set_setting(k, s[k])
	var actions := {
		"move_forward": [key(KEY_W), key(KEY_UP), axis(JOY_AXIS_LEFT_Y, -1)], "move_back": [key(KEY_S), key(KEY_DOWN), axis(JOY_AXIS_LEFT_Y, 1)],
		"move_left": [key(KEY_A), key(KEY_LEFT), axis(JOY_AXIS_LEFT_X, -1)], "move_right": [key(KEY_D), key(KEY_RIGHT), axis(JOY_AXIS_LEFT_X, 1)],
		"look_left": [axis(JOY_AXIS_RIGHT_X, -1)], "look_right": [axis(JOY_AXIS_RIGHT_X, 1)], "look_up": [axis(JOY_AXIS_RIGHT_Y, -1)], "look_down": [axis(JOY_AXIS_RIGHT_Y, 1)],
		"run": [key(KEY_SHIFT), pad(JOY_BUTTON_LEFT_STICK)], "jump": [key(KEY_SPACE), pad(JOY_BUTTON_A)], "interact": [key(KEY_E), pad(JOY_BUTTON_X)],
		"auto_walk": [key(KEY_R)], "pause": [key(KEY_ESCAPE), pad(JOY_BUTTON_START)], "toggle_debug": [key(KEY_F3)]}
	for a in actions: ProjectSettings.set_setting("input/" + a, {"deadzone": 0.2, "events": actions[a]})
	print("saved ", ProjectSettings.save()); quit()
