extends CanvasLayer
## F3 shows live performance. Also a repeatable benchmark and fixed camera views:
##   browser:  index.html?bench=1   or  ?view=3
##   desktop:  godot --path . -- --bench=1   or  -- --view=3 --shot=/path.png

const VIEWS := [
	# position (eye), yaw degrees, pitch degrees
	[Vector3(3.9, 1.62, 10.6), 14.0, 4.0],      # 0 just inside the gate
	[Vector3(1.2, 1.62, 2.6), 14.0, 9.0],       # 1 house front
	[Vector3(3.6, 1.62, 3.2), -44.0, 0.0],      # 2 pergola
	[Vector3(-0.2, 1.74, -5.4), -22.0, -8.0],   # 3 kitchen from the door
	[Vector3(2.0, 1.74, -9.7), 128.0, -8.0],    # 4 kitchen towards the bed
	[Vector3(3.2, 4.5, -3.2), -152.0, -7.0],    # 5 balcony, yard and hills
	[Vector3(-6.0, 1.62, 11.0), 40.0, -8.0],    # 6 garden
	[Vector3(-3.0, 1.62, 18.6), -28.0, 3.0],    # 7 road and gate
	[Vector3(7.0, 1.62, -6.2), -42.0, -6.0],    # 8 outdoor kitchen
	[Vector3(-3.0, 1.62, 17.4), 78.0, 5.0],     # 9 along the road
	[Vector3(-3.1, 1.74, -7.7), 119.0, -10.0],    # 10 living room, sofa
	[Vector3(-6.0, 1.74, -7.3), -108.0, -10.0],  # 11 living room, piano
	[Vector3(-4.6, 1.74, -8.75), 32.0, -14.0],  # 12 bedroom
	[Vector3(-3.3, 1.74, -8.6), 12.0, -10.0],   # 13 pantry
	[Vector3(4.2, 4.5, -3.0), 172.0, -5.0],     # 14 balcony towards the village
	[Vector3(-12.0, 1.62, 16.8), 100.0, 2.0],   # 15 road west
	[Vector3(12.0, 1.62, 16.8), -112.0, 2.0],   # 16 road east
	[Vector3(2.6, 1.62, 6.6), 0.0, -4.0],       # 17 bebia in the yard
	[Vector3(1.4, 1.62, 18.6), 192.0, -10.0],   # 18 Tsiala on her bench
	[Vector3(-16.4, 1.62, 18.6), 160.0, -8.0],  # 19 Eteri at her gate
	[Vector3(22.6, 1.62, 16.6), -64.0, -4.0],  # 20 Nodari
	[Vector3(0.02, 1.28, -7.45), -90.0, -20.0], # 21 your seat in the kitchen
	[Vector3(5.3, 1.16, -1.7), -90.0, -8.0],    # 22 supper under the vine
]
const SECONDS_PER_VIEW := 2.6

@export var player: Player
@onready var _label: Label = $Label
var _bench := -1.0
var _tour: Array[int] = []
var _samples: Array[PackedFloat32Array] = []
var _shot := ""
var _last := 0
var _trace := false
var _trace_time := 0.0


func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	_label.hide()
	var args := _arguments()
	if args.has("view"):
		_go(int(args["view"]))
	if args.has("lang"):
		TranslationServer.set_locale(args["lang"])
	var hud := get_tree().get_first_node_in_group("hud") as Hud
	if args.has("free"):               # walk around without the story
		hud.story_enabled = false
	if args.has("chapter"):            # start in the middle of the day: ?chapter=signal&flags=ate,met_tsiala
		Game.reset()
		for flag: String in str(args.get("flags", "")).split(",", false):
			Game.set_flag(flag)
		Game.chapter = args["chapter"]
		Game.minutes = float(args.get("time", Day1.HOURS[Game.chapter][0])) * 60.0
		Game.save_game()
	elif args.has("time"):
		Game.minutes = float(args["time"]) * 60.0
	if args.has("bench"):
		# ?bench=1&only=11,21 measures some views; &off=people or &off=shadows shows what the people cost
		for i in VIEWS.size():
			if not args.has("only") or str(i) in str(args["only"]).split(","):
				_tour.append(i)
		for i in _tour.size():
			_samples.append(PackedFloat32Array())
		get_tree().call_group("hud", "hide")
		_bench = -4.0   # let shaders compile first
		_go(_tour[0])
		if args.has("off"):
			for who: Character in get_tree().get_nodes_in_group("characters"):
				who.visible = args["off"] != "people"
				who.process_mode = PROCESS_MODE_INHERIT if who.visible else PROCESS_MODE_DISABLED
				for mesh: MeshInstance3D in who.find_children("*", "MeshInstance3D", true, false):
					mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_trace = args.has("trace")
	if args.has("shot"):
		_shot = args["shot"]
		get_tree().create_timer(1.2).timeout.connect(_save_shot)


func _arguments() -> Dictionary:
	var out := {}
	var parts: PackedStringArray = OS.get_cmdline_user_args()
	if OS.has_feature("web"):
		var query: Variant = JavaScriptBridge.eval("location.search.slice(1)", true)
		parts = str(query).split("&", false)
	for part in parts:
		var pair := part.trim_prefix("--").split("=")
		out[pair[0]] = pair[1] if pair.size() > 1 else "1"
	return out


func _go(index: int) -> void:
	var view: Array = VIEWS[index % VIEWS.size()]
	get_tree().paused = false
	player.set_physics_process(false)
	player.global_position = view[0] - Vector3.UP * Player.EYE_HEIGHT
	player.set_look(deg_to_rad(view[1]), deg_to_rad(view[2]))
	get_tree().call_group("hud", "hide")


func _process(delta: float) -> void:
	if Input.is_action_just_pressed("toggle_debug"):
		_label.visible = not _label.visible
	if _label.visible:
		_label.text = "%d FPS   %.1f ms\n%d draw calls\n%d k triangles\n%.0f MB video memory" % [
			Engine.get_frames_per_second(), 1000.0 / maxf(Engine.get_frames_per_second(), 1.0),
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1000.0,
			Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0]
	if _trace:   # used by tests/browser_test.mjs
		_trace_time += delta
		if _trace_time > 0.1:
			_trace_time = 0.0
			var target := player.get_node("Head/Camera/Interactor").current as Interactable
			print("TRACE ", JSON.stringify({"x": snappedf(player.position.x, 0.01), "y": snappedf(player.position.y, 0.01), "z": snappedf(player.position.z, 0.01), "yaw": snappedf(rad_to_deg(player.rotation.y), 0.1), "story": get_parent().get_node("Day1").debug_state(), "pitch": snappedf(rad_to_deg(player.head.rotation.x), 0.1), "ray": str(player.interactor_hit()), "target": target.prompt_key if target else (get_tree().get_first_node_in_group("hud") as Hud).seat_action, "at": str(target.get_parent().name) if target else "", "active": player.controls_enabled}))
	if not _samples.is_empty():
		_step_benchmark(delta)


func _step_benchmark(delta: float) -> void:
	var now := Time.get_ticks_usec()
	var frame := (now - _last) / 1000.0
	_last = now
	var before := int(floorf(_bench / SECONDS_PER_VIEW))
	_bench += delta
	var index := int(floorf(_bench / SECONDS_PER_VIEW))
	if index >= _tour.size():
		_report()
		_samples.clear()
		return
	if index != before:
		_go(_tour[maxi(index, 0)])
	elif index >= 0 and fmod(_bench, SECONDS_PER_VIEW) > 0.5:
		_samples[index].append(frame)
		player.rotate_y(0.12 * delta)
	if index != before and index > 0:
		_note(index - 1)


var _stats := {}
func _note(index: int) -> void:
	_stats[index] = [Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
		Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)]


func _report() -> void:
	_note(_tour.size() - 1)
	var rows := []
	for i in _samples.size():
		var s := _samples[i].duplicate()
		s.sort()
		var total := 0.0
		for v in s:
			total += v
		rows.append({"view": _tour[i], "fps": snappedf(1000.0 * s.size() / total, 0.1),
			"p99_ms": snappedf(s[int(s.size() * 0.99)], 0.1), "draws": _stats[i][0], "tris": _stats[i][1]})
	var result := JSON.stringify({"renderer": RenderingServer.get_video_adapter_name(),
		"size": str(get_viewport().get_visible_rect().size), "window": str(DisplayServer.window_get_size()),
		"video_mb": snappedf(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, 1), "views": rows})
	print("BENCH ", result)
	if OS.has_feature("web"):   # only reaches the local test server
		JavaScriptBridge.eval("fetch('/bench',{method:'POST',body:%s}).catch(()=>{})" % JSON.stringify(result))
	if not OS.has_feature("web"):
		get_tree().quit()


func _save_shot() -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(_shot)
	get_tree().quit()
