extends Node
## Assembles scenes/ from the generated models. Re-running OVERWRITES scenes/*.tscn.
const M := "res://assets/models/"
var world: Node3D
func own(n: Node, r: Node) -> void:
	for c in n.get_children():
		if c.owner == null: c.owner = r   # nodes inside imported models keep their own owner
		if c.scene_file_path == "": own(c, r)
		elif c.get_parent().name == "Props": r.set_editable_instance(c, true)   # lets us store shadow/visibility tweaks
func add(p: Node, n: Node, nm := "") -> Node:
	if nm != "": n.name = nm
	p.add_child(n, true); return n
func inst(p: Node, path: String, pos := Vector3.ZERO, yaw := 0.0, scale := 1.0, rot := Vector3.ZERO) -> Node3D:
	var n: Node3D = load(M + path + ".glb").instantiate(); n.name = path.get_file().to_pascal_case(); n.position = pos; n.rotation_degrees = rot + Vector3(0, yaw, 0); n.scale = Vector3.ONE * scale
	p.add_child(n, true); return n
func box(size: Vector3, pos := Vector3.ZERO) -> CollisionShape3D:
	var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = size; c.shape = s; c.position = pos; return c
func usable(p: Node, prompt: String, size: Vector3, pos: Vector3, msg := "") -> Interactable:
	var i := Interactable.new(); i.prompt_key = prompt; i.message_key = msg; i.position = pos; add(p, i, "Interactable"); add(i, box(size), "Shape"); return i
func speaker(p: Node, stream: String, pos: Vector3, db: float, unit: float, maxd: float, auto := false) -> AudioStreamPlayer3D:
	var a := AudioStreamPlayer3D.new(); a.position = pos; a.volume_db = db; a.unit_size = unit; a.max_distance = maxd; a.autoplay = auto; a.panning_strength = 1.4
	if stream != "": a.stream = load("res://assets/audio/" + stream)
	add(p, a, "Speaker"); return a
func save(n: Node, path: String) -> void:
	own(n, n); var s := PackedScene.new(); s.pack(n); print(path, " ", error_string(ResourceSaver.save(s, path)))
func scr(n: Node, path: String) -> Node: n.set_script(load("res://scripts/" + path)); return n

func door(p: Node, nm: String, model: String, pos: Vector3, size: Vector3, deg: float, o: String, c: String, yaw := 0.0) -> void:
	var d: HingedDoor = HingedDoor.new(); d.position = pos; d.rotation_degrees.y = yaw; d.open_degrees = deg; add(p, d, nm); inst(d, model)
	var b := StaticBody3D.new(); add(d, b, "Body"); var sh := box(size, Vector3(size.x / 2, size.y / 2, 0)); add(b, sh, "Shape")
	d.blocker = sh; d.interactable = usable(d, "PROMPT_OPEN", size + Vector3(0.05, 0, 0.12), Vector3(size.x / 2, size.y / 2, 0)); d.speaker = speaker(d, "", Vector3(size.x / 2, 1, 0), 0, 3, 25)
	d.open_sound = load("res://assets/audio/" + o); d.close_sound = load("res://assets/audio/" + c)

func scatter(p: Node, key: String, model: String, list: Array, cell: float, range_end: float, shadow := false) -> void:
	var src: Node = load(M + "plants/%s.glb" % model).instantiate(); var mi: MeshInstance3D = src.find_children("*", "MeshInstance3D", true, false)[0]
	var cells := {}
	for t in list:
		var k := Vector2i(floori(t[0] / cell), floori(t[2] / cell))
		if not cells.has(k): cells[k] = []
		cells[k].append(t)
	for k in cells:
		var o := Vector3((k.x + 0.5) * cell, 0, (k.y + 0.5) * cell); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = mi.mesh; mm.instance_count = cells[k].size()
		for i in cells[k].size():
			var t: Array = cells[k][i]; mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, t[3]).scaled(Vector3(t[4], t[5], t[4])), Vector3(t[0], t[1], t[2]) - o))
		var n := MultiMeshInstance3D.new(); n.multimesh = mm; n.position = o; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if range_end > 0: n.visibility_range_end = range_end; n.visibility_range_end_margin = 2.0
		add(p, n, "%s_%d_%d" % [key, k.x, k.y])
	src.free()

func build_player() -> void:
	var p := CharacterBody3D.new(); p.name = "Player"; p.collision_layer = 2; p.collision_mask = 9; p.floor_max_angle = deg_to_rad(48); p.floor_snap_length = 0.35; scr(p, "player/player.gd")
	var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = 0.26; s.height = 1.74; c.shape = s; c.position.y = 0.87; add(p, c, "Shape")
	var h := Node3D.new(); h.position.y = 1.62; add(p, h, "Head"); var cam := Camera3D.new(); cam.fov = 70; cam.near = 0.06; cam.far = 700; cam.current = true; add(h, cam, "Camera")
	var r := Interactor.new(); r.target_position = Vector3(0, 0, -2.3); r.collision_mask = 5; r.collide_with_areas = true; r.player = p; add(cam, r, "Interactor")
	var ph: Node3D = inst(cam, "story/phone", Vector3(.12, -.215, -.36), 0, 1, Vector3(-14, 14, 4)); ph.name = "Phone"; ph.visible = false
	var a := AudioStreamPlayer.new(); a.volume_db = -14; add(p, a, "Feet"); save(p, "res://scenes/player.tscn"); p.free()

func label(nm: String, text: String, size: int, shadow := true) -> Label:
	var l := Label.new(); l.name = nm; l.text = text; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.add_theme_font_size_override("font_size", size); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_color_override("font_color", Color(1, 0.97, 0.9))
	if shadow: l.add_theme_constant_override("outline_size", 6); l.add_theme_color_override("font_outline_color", Color(0.1, 0.08, 0.05, 0.75))
	return l
func band(l: Control, top: float, bottom: float) -> Control:
	l.anchor_left = 0.12; l.anchor_right = 0.88; l.anchor_top = top; l.anchor_bottom = bottom; l.offset_left = 0; l.offset_right = 0; l.offset_top = 0; l.offset_bottom = 0; l.mouse_filter = Control.MOUSE_FILTER_IGNORE; return l
func build_hud() -> void:
	var h := CanvasLayer.new(); h.name = "Hud"; scr(h, "ui/hud.gd")
	var x := Panel.new(); var st := StyleBoxFlat.new(); st.bg_color = Color(1, 0.98, 0.92); st.set_corner_radius_all(4); st.shadow_color = Color(0, 0, 0, 0.35); st.shadow_size = 2; x.add_theme_stylebox_override("panel", st); x.set_anchors_preset(Control.PRESET_CENTER); x.offset_left = -3; x.offset_top = -3; x.offset_right = 3; x.offset_bottom = 3; x.mouse_filter = Control.MOUSE_FILTER_IGNORE; add(h, x, "Crosshair")
	add(h, band(label("Prompt", "", 20), 0.56, 0.62)); var ms: Label = band(label("Message", "", 23), 0.76, 0.92); ms.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; add(h, ms)
	var m := ColorRect.new(); m.color = Color(0.07, 0.09, 0.05, 0.55); m.set_anchors_preset(Control.PRESET_FULL_RECT); add(h, m, "Menu")
	add(m, band(label("Title", "TITLE", 60), 0.24, 0.38)); add(m, band(label("Subtitle", "SUBTITLE", 23), 0.385, 0.45)); add(m, band(label("Controls", "CONTROLS", 17), 0.78, 0.9))
	for b in [["Play", "PLAY", 0.52, 24, 170], ["NewDay", "NEW_DAY", 0.635, 17, 150], ["Language", "LANGUAGE", 0.71, 17, 90]]:
		var u := Button.new(); u.text = b[1]; u.anchor_left = 0.5; u.anchor_right = 0.5; u.anchor_top = b[2]; u.anchor_bottom = b[2]; u.offset_left = -b[4]; u.offset_right = b[4]; u.offset_bottom = b[3] * 2.4; u.add_theme_font_size_override("font_size", b[3])
		for q in [["normal", Color(0.55, 0.16, 0.13)], ["hover", Color(0.68, 0.22, 0.16)], ["pressed", Color(0.4, 0.1, 0.09)], ["focus", Color(0, 0, 0, 0)]]:
			var sb := StyleBoxFlat.new(); sb.bg_color = q[1] if b[0] == "Play" or q[0] == "focus" else Color(0, 0, 0, 0.25 if q[0] == "normal" else 0.5); sb.set_corner_radius_all(5); u.add_theme_stylebox_override(q[0], sb)
		add(m, u, b[0])
	build_story_ui(h, m)
	own(h, h)
	for n in h.get_meta("unique"): h.get_node(n).unique_name_in_owner = true
	h.remove_meta("unique")
	for n in ["Crosshair", "Prompt", "Message", "Menu", "Menu/Play", "Menu/Language"]: h.get_node(n).unique_name_in_owner = true
	save(h, "res://scenes/hud.tscn"); h.free()

func panel(rect: Array, pad := 18) -> PanelContainer:   # [left, top, right, bottom] as parts of the screen
	var p := PanelContainer.new(); var sb := StyleBoxFlat.new(); sb.bg_color = Color(0.1, 0.075, 0.055, 0.86); sb.set_corner_radius_all(8); sb.set_content_margin_all(pad); sb.border_color = Color(0.62, 0.2, 0.16); sb.border_width_left = 5; p.add_theme_stylebox_override("panel", sb)
	p.anchor_left = rect[0]; p.anchor_top = rect[1]; p.anchor_right = rect[2]; p.anchor_bottom = rect[3]; p.mouse_filter = Control.MOUSE_FILTER_IGNORE; return p
func build_story_ui(h: Node, menu: Control) -> void:
	var o := panel([0.02, 0.03, 0.02, 0.03], 12); o.grow_horizontal = Control.GROW_DIRECTION_END; add(h, o, "Objective"); var ov := VBoxContainer.new(); add(o, ov, "Box")
	var ck := label("Clock", "", 15, false); ck.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT; ck.modulate = Color(1, 0.86, 0.6); ck.autowrap_mode = TextServer.AUTOWRAP_OFF; add(ov, ck); var ot := label("ObjectiveText", "", 18, false); ot.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT; ot.custom_minimum_size.x = 330; add(ov, ot)
	var sg := panel([0.36, 0.1, 0.64, 0.1], 12); add(h, sg, "SignalBox"); var sv := VBoxContainer.new(); add(sg, sv, "Box"); add(sv, label("SignalText", "", 17, false)); var pb := ProgressBar.new(); pb.custom_minimum_size.y = 14; pb.show_percentage = false; add(sv, pb, "SignalBar")
	var d := panel([0.14, 0.95, 0.86, 0.95]); d.grow_vertical = Control.GROW_DIRECTION_BEGIN; scr(d, "ui/dialogue_box.gd"); d.hud = h; add(h, d, "Dialogue"); var dv := VBoxContainer.new(); dv.add_theme_constant_override("separation", 8); add(d, dv, "Box")
	var hb := HBoxContainer.new(); add(dv, hb, "Top"); var sn := label("Speaker", "", 21, false); sn.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT; sn.size_flags_horizontal = Control.SIZE_EXPAND_FILL; add(hb, sn); var hi := label("Hint", "[E]", 15, false); hi.autowrap_mode = TextServer.AUTOWRAP_OFF; hi.modulate.a = 0.6; add(hb, hi)
	var ln := label("Line", "", 24, false); ln.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT; ln.custom_minimum_size.y = 40; add(dv, ln); var ch := VBoxContainer.new(); add(dv, ch, "Choices")
	var f := ColorRect.new(); f.color = Color(0.02, 0.02, 0.04, 0); f.set_anchors_preset(Control.PRESET_FULL_RECT); f.mouse_filter = Control.MOUSE_FILTER_IGNORE; add(h, f, "Fade"); h.move_child(f, d.get_index())
	var e := Control.new(); e.set_anchors_preset(Control.PRESET_FULL_RECT); add(h, e, "DayEnd"); add(e, band(label("EndTitle", "DAY_END", 46), 0.16, 0.28)); var st: Label = band(label("Stats", "", 22), 0.34, 0.62); st.add_theme_constant_override("line_spacing", 10); add(e, st); add(e, band(label("Tomorrow", "TOMORROW", 21), 0.66, 0.73))
	var ag: Button = menu.get_node("Play").duplicate(); ag.text = "AGAIN"; ag.anchor_top = 0.78; ag.anchor_bottom = 0.78; add(e, ag, "Again"); h.move_child(menu, -1)
	h.set_meta("unique", ["Menu/NewDay", "Objective", "Objective/Box/Clock", "Objective/Box/ObjectiveText", "SignalBox", "SignalBox/Box/SignalText", "SignalBox/Box/SignalBar", "Dialogue/Box/Top/Speaker", "Dialogue/Box/Top/Hint", "Dialogue/Box/Line", "Dialogue/Box/Choices", "Fade", "DayEnd", "DayEnd/Stats", "DayEnd/Again"])

func mark(p: Node, nm: String, pos: Vector3, yaw := 0.0) -> Marker3D:
	var k := Marker3D.new(); k.position = pos; k.rotation_degrees.y = yaw; add(p, k, nm); return k
func thing(p: Node, nm: String, prompt: String, pos: Vector3, size: Vector3, off := Vector3.ZERO) -> Node3D:   # something the story switches on and off
	var n := Node3D.new(); n.position = pos; add(p, n, nm + "Node"); usable(n, prompt, size, off).name = nm; return n
func build_people() -> void:
	# Places: people face +Z at yaw 0, so 180 looks north (towards the house). The four last ones are for the player, who faces -Z.
	var P: Node3D = add(world, Node3D.new(), "Places"); P.add_to_group("places", true)
	for q in [["Sweep1", 2.4, 0, 3.6, 150], ["Sweep2", -.6, 0, .9, 30], ["Garden", -4.6, 0, 4.6, -90], ["Serve", .35, .12, -8.45, 0], ["Stove", .2, .12, -10.05, 180], ["GateInside", 3.5, 0, 10.7, 0],
		["TsialaBench", 2.0, 0, 21.18, 180], ["EteriGate", -17.2, 0, 20.2, 180], ["NodariCar", 24.9, 0, 15.5, -80], ["Spring", 6.7, 0, 20.4, 160], ["SignalSpot", 8.3, 0, 20.3, 0], ["BebiaSupper", 6.75, 0, -2.74, -42],
		["Welcome", 3.6, 0, 8.4, 0], ["KitchenLeave", -.55, .12, -6.45, 0], ["Bedroom", -4.7, .12, -9.1, 180], ["EteriTalk", -16.4, 0, 18.2, -90], ["SupperLeave", 4.35, 0, -1.3, 0]]: mark(P, q[0], Vector3(q[1], q[2], q[3]), q[4])
	var S: Node3D = add(world, Node3D.new(), "Story")
	thing(S, "KitchenSeat", "PROMPT_SIT", Vector3(.02, .12, -7.45), Vector3(.55, .95, .55), Vector3(0, .5, 0))
	var ks: Node = S.get_node("KitchenSeatNode/KitchenSeat"); mark(ks, "Marker", Vector3(0, -.5, 0), -90)
	thing(S, "SupperSeat", "PROMPT_SIT", Vector3(5.3, 0, -1.7), Vector3(.7, .95, .7), Vector3(0, .5, 0)); mark(S.get_node("SupperSeatNode/SupperSeat"), "Marker", Vector3(-.05, -.5, 0), -90)
	var pl: Node3D = inst(S, "story/plate", Vector3(.66, .9, -7.38)); pl.name = "Plate"; pl.visible = false; pl.name = "Plate"
	thing(S, "Bag", "PROMPT_UNPACK", Vector3(-5.2, .4, -8.72), Vector3(.5, .7, .5)); thing(S, "Bed", "PROMPT_SLEEP", Vector3(-5.98, .7, -9.95), Vector3(1.15, .75, 2.0)); thing(S, "SignalSpot", "PROMPT_SIGNAL", Vector3(8.3, 1.0, 21.8), Vector3(2.6, 1.8, 1.2))
	for c in [["Green", -9.62], ["Red", -9.36]]: inst(thing(S, c[0] + "Jar", "PROMPT_TAKE_" + c[0].to_upper(), Vector3(-3.665, 1.116, c[1]), Vector3(.2, .3, .2), Vector3(.02, .1, 0)), "story/jar_" + c[0].to_lower(), Vector3.ZERO, 90)
	var su: Node3D = add(S, Node3D.new(), "Supper"); su.visible = false; inst(su, "story/supper", Vector3(6.2, .78, -1.72)); inst(su, "story/supper", Vector3(6.8, .78, -2.2), 160)
	var C: Node3D = add(world, Node3D.new(), "People")
	for w in [["bebia", 2.4, 3.6], ["tsiala", 2.0, 21.18], ["eteri", -17.2, 20.2], ["nodari", 24.9, 15.5]]:
		var b := Character.new(); b.id = w[0]; b.position = Vector3(w[1], .1, w[2]); add(C, b, w[0].capitalize()); inst(b, "characters/" + w[0]); var cs := CollisionShape3D.new(); var cap := CapsuleShape3D.new(); cap.radius = .24; cap.height = 1.5; cs.shape = cap; cs.position.y = .78; add(b, cs, "Shape"); b.interactable = usable(b, "PROMPT_TALK", Vector3(.62, 1.6, .62), Vector3(0, .85, 0))
	# daylight and the lamps of the evening
	var ev: Node3D = add(world, Node3D.new(), "EveningLights")
	for q in [["Pergola", Vector3(6.3, 1.75, -1.85), 3.0, 7.5], ["Porch", Vector3(.1, 2.35, -3.6), 1.4, 6.0], ["Balcony", Vector3(-2.2, 4.7, -3.6), 1.0, 5.0], ["StreetGate", Vector3(3.2, 3.2, 13.2), 1.3, 8.0]]:
		var li := OmniLight3D.new(); li.position = q[1]; li.light_color = Color(1, .8, .56); li.omni_range = q[3]; li.light_energy = 0; li.light_specular = .2; li.set_meta("energy", q[2]); add(ev, li, q[0])
	var dl := Daylight.new(); dl.sun = world.get_node("Sun"); dl.world = world.get_node("WorldEnvironment"); dl.evening_lights = ev; add(world, dl, "Daylight")
func bake_navigation() -> void:   # where people can walk; doors do not count as walls because people open them
	var nm := NavigationMesh.new(); nm.cell_size = .08; nm.cell_height = .08; nm.agent_radius = .24; nm.agent_height = 1.6; nm.agent_max_climb = .32; nm.agent_max_slope = 40; nm.region_min_size = 6; nm.edge_max_length = 4; nm.edge_max_error = 1.3;
	nm.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS; nm.geometry_collision_mask = 1; nm.filter_baking_aabb = AABB(Vector3(-36.5, -2, -21), Vector3(73, 6, 44))
	var hinged := world.find_children("*", "HingedDoor", true, false)
	for d in hinged: d.get_node("Body").collision_layer = 0
	var src := NavigationMeshSourceGeometryData3D.new(); NavigationServer3D.parse_source_geometry_data(nm, src, world); NavigationServer3D.bake_from_source_geometry_data(nm, src)
	for d in hinged: d.get_node("Body").collision_layer = 1
	var rg := NavigationRegion3D.new(); rg.navigation_mesh = nm; add(world, rg, "WalkingMap"); print("walking map: ", nm.get_polygon_count(), " polygons")

func _ready() -> void:
	await get_tree().process_frame
	build_player(); build_hud()
	world = Node3D.new(); world.name = "Village"
	# --- light and air
	var we := WorldEnvironment.new(); var e := Environment.new(); var sky := Sky.new(); var pm := ShaderMaterial.new(); pm.shader = load("res://shaders/sky.gdshader"); pm.set_shader_parameter("panorama", load("res://assets/sky/summer_sky.png")); pm.set_shader_parameter("energy", 1.35); sky.sky_material = pm; sky.radiance_size = Sky.RADIANCE_SIZE_128
	e.background_mode = Environment.BG_SKY; e.sky = sky; e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; e.ambient_light_energy = 1.0; e.ambient_light_sky_contribution = 0.75; e.ambient_light_color = Color(0.78, 0.76, 0.66); e.tonemap_mode = Environment.TONE_MAPPER_FILMIC; e.tonemap_exposure = 1.0; e.tonemap_white = 4.0
	e.fog_enabled = true; e.fog_light_color = Color(0.66, 0.75, 0.84); e.fog_density = 0.0016; e.fog_sky_affect = 0.0; e.fog_sun_scatter = 0.12; e.fog_aerial_perspective = 0.0
	we.environment = e; add(world, we, "WorldEnvironment")
	var sun := DirectionalLight3D.new(); sun.look_at_from_position(Vector3(-0.376, 0.741, 0.557) * 50, Vector3.ZERO); sun.light_color = Color(1, 0.93, 0.8); sun.light_energy = 1.35; sun.shadow_enabled = true; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS; sun.directional_shadow_max_distance = 48; sun.directional_shadow_split_1 = 0.25; sun.shadow_bias = 0.04; sun.shadow_normal_bias = 1.2; sun.directional_shadow_blend_splits = true; add(world, sun, "Sun")
	# --- places
	var land: Node3D = inst(world, "terrain/terrain"); land.name = "Terrain"
	var house: Node3D = add(world, Node3D.new(), "House"); inst(house, "house/house"); var kf: Node3D = inst(house, "house/kitchen_furniture"); kf.find_children("*", "MeshInstance3D", true, false)[0].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; world.set_editable_instance(kf, true)
	door(house, "KitchenDoor", "house/door_kitchen", Vector3(-0.39, 0.13, -4.72), Vector3(0.98, 2.05, 0.09), 105, "door_open.wav", "door_close.wav")
	# rooms in the west half of the ground floor
	for n in ["living_room", "bedroom", "pantry"]:
		var room: Node3D = inst(house, "house/" + n); var rm: MeshInstance3D = room.find_children("*", "MeshInstance3D", true, false)[0]
		rm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; rm.visibility_range_end = 13.0; world.set_editable_instance(room, true)
	door(house, "FrontRoomDoor", "house/door_green", Vector3(-4.41, 0.13, -4.72), Vector3(1.08, 2.0, 0.09), -98, "door_open.wav", "door_close.wav", 180)
	door(house, "BedroomDoor", "house/door_inner", Vector3(-4.21, 0.125, -8.4), Vector3(0.78, 1.96, 0.07), -88, "door_open.wav", "door_close.wav", 180)
	var yard: Node3D = add(world, Node3D.new(), "Yard")
	for n in ["fences", "outdoor_kitchen", "pergola", "yard_objects", "laundry"]: inst(yard, "yard/" + n)
	door(yard, "Gate", "yard/gate_leaf", Vector3(3.38, 0, 12), Vector3(1.16, 2.05, 0.09), 100, "gate_open.wav", "gate_close.wav")
	var village: Node3D = add(world, Node3D.new(), "Village")
	inst(village, "yard/neighbour_a", Vector3(18, 0.0, 29), 180); inst(village, "yard/neighbour_b", Vector3(-18.5, 0.0, 28.5), 172)
	var homes: Array = JSON.parse_string(FileAccess.get_file_as_string("res://pipeline/village.json"))   # [model, x, y, z, yaw] from village.py
	for h in homes: inst(village, "village/" + h[0], Vector3(h[1], h[2], h[3]), h[4])
	for n in ["village_west", "village_middle", "village_east"]: inst(village, "village/" + n)
	for i in 5: inst(village, "yard/power_pole", Vector3(-40 + i * 20.0, -0.1, 14.4 if i != 2 else 14.6))
	var wires := MeshInstance3D.new(); var im := ImmediateMesh.new(); im.surface_begin(Mesh.PRIMITIVE_LINES)
	for i in 4:
		for z in [-0.65, 0.0, 0.65]:
			for k in 10:
				for q in [k, k + 1]: var t: float = q / 10.0; im.surface_add_vertex(Vector3(-40 + (i + t) * 20.0, (6.9 if z != 0.0 else 7.2) - 0.7 * 4 * t * (1 - t), 14.4 + z))
	im.surface_end(); var arr := ArrayMesh.new(); arr.add_surface_from_arrays(Mesh.PRIMITIVE_LINES, im.surface_get_arrays(0)); wires.mesh = arr; wires.material_override = load("res://assets/materials/iron.tres"); wires.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add(village, wires, "Wires")
	# --- plants
	var plants: Node3D = add(world, Node3D.new(), "Plants"); inst(plants, "plants/vine_canopy"); inst(plants, "plants/plum", Vector3(-9.5, 0, -12.6), 40); inst(plants, "plants/apple", Vector3(-3.2, 0, 8.6), 100, 0.95); inst(plants, "plants/plum", Vector3(11.8, 0, -4.4 + 1.0), 200, 0.9)
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://pipeline/scatter.json"))
	for k in data: data[k] = data[k].filter(func(t: Array) -> bool:
		for h in homes:
			if Vector2(t[0] - h[1], t[2] - h[3]).length() < (9.0 if k.begins_with("pine") or k == "tree_far" else 6.0): return false
		for q in [Vector3(-20.3, -3.5, 3.4), Vector3(21.8, -4.5, 3.4), Vector3(-22.5, 3.5, 2.6), Vector3(27, -7.5, 2.6), Vector3(14.3, 26, 2.6), Vector3(43, 26, 2.6), Vector3(8.3, 22.0, 2.4), Vector3(-33, 20, 2.4), Vector3(26.6, 13.9, 2.4)]:
			if Vector2(t[0] - q.x, t[2] - q.y).length() < q.z: return false
		return true)
	for t in data["walnut"]: inst(plants, "plants/walnut", Vector3(t[0], t[1], t[2]), rad_to_deg(t[3]), t[4])
	for k in ["pine_a", "pine_b"]: scatter(plants, k, k, data[k], 48.0, 0, true)
	for k in ["pine_far_a", "pine_far_b", "tree_far"]: scatter(plants, k, k, data[k], 180.0, 0)
	for k in ["tomato_plant", "greens", "corn_plant", "marigolds"]: scatter(plants, k, k, data[k], 40.0, 45, true)
	scatter(plants, "bush", "bush", data["bush"], 24.0, 0, true); scatter(plants, "grass", "grass_tuft", data["grass_tuft"], 12.0, 36); scatter(plants, "grass_flower", "grass_flower_tuft", data["grass_flower_tuft"], 17.0, 40)
	# --- everyday things
	var P: Node3D = add(world, Node3D.new(), "Props"); var Y := 0.12
	var L := [ # kitchen
		["barrel_stove", -1.8, Y + .02, -10.35, 0], ["vintage_electric_kettle", -1.83, Y + .87, -10.25, 150], ["painted_wooden_cabinet", -2.0, Y, -8.7, 90], ["vintage_day_bed", -1.88, Y, -6.02, 90], ["painted_wooden_stool", 2.12, Y, -5.5, 10], ["Television_01", 2.1, Y + .575, -5.52, -42],
		["painted_wooden_chair_01", 0.98, Y, -6.62, 184], ["painted_wooden_chair_01", 1.5, Y, -8.12, 4], ["painted_wooden_chair_02", 0.02, Y, -7.45, 82], ["wall_clock", 2.485, Y + 1.95, -9.2, -90],
		["pot_enamel_01", -.5, Y + .885, -10.7, 30, 1.25], ["wooden_cutting_board", 1.1, Y + .885, -10.62, 12], ["yellow_onion", 1.05, Y + .92, -10.6, 0], ["yellow_onion", 1.18, Y + .92, -10.68, 70], ["wooden_bowl_01", 1.5, Y + .77, -7.62, 0], ["food_apple_01", 1.46, Y + .81, -7.6, 0], ["food_apple_01", 1.54, Y + .81, -7.66, 90], ["food_pomegranate_01", 1.5, Y + .82, -7.55, 40], ["metal_jug", 1.62, Y + .77, -7.3, 60, .8],
		["wooden_bucket_01", -1.25, Y, -10.65, 20, .8], ["wicker_basket_01", -1.95, Y + 1.18, -9.0, 80], ["brass_pot_01", -1.98, Y + 1.18, -8.45, 0, .8], ["wooden_broom", .95, Y + .12, -5.12, 0, 1, Vector3(-8, 0, 0)], ["brass_pan_01", -.05, Y + .885, -10.62, 200],
		# outdoor kitchen
		["pot_enamel_01", 9.7, 1.02, -11.55, 15, 1.7], ["electric_stove", 11.35, .1, -11.7, 0], ["small_lpg_tank", 10.75, .1, -11.35, 0], ["metal_jug", 11.5, 1.77, -11.93, 0], ["brass_pot_01", 11.95, 1.77, -11.93, 0], ["planter_pot_clay", 12.4, 1.77, -11.93, 0, .8], ["wooden_cutting_board", 12.3, .945, -9.0, 8], ["yellow_onion", 12.3, .98, -8.95, 0], ["yellow_onion", 12.42, .98, -9.05, 50], ["wicker_basket_01", 11.75, .945, -9.0, 15], ["food_apple_01", 11.72, .98, -9.0, 0], ["wooden_bucket_01", 8.9, .1, -8.7, 0], ["painted_wooden_stool", 10.2, .1, -10.1, 25, .8], ["plastic_crate_01", 11.8, .365, -9.0, 5], 
		# pergola
		["tea_set_01", 7.1, .78, -1.9, 5], ["metal_jug", 8.35, .78, -1.7, 100], ["wooden_bowl_01", 7.95, .78, -2.1, 0], ["food_pomegranate_01", 7.92, .82, -2.08, 0], ["food_apple_01", 8.02, .82, -2.14, 60], ["plastic_monobloc_chair_01", 5.3, 0, -1.7, 80], ["plastic_monobloc_chair_01", 9.95, 0, -2.2, -105], ["plastic_monobloc_chair_01", 4.6, 0, .6, 150],
		# yard
		["rubber_boots", -.95, 0, -4.12, 10], ["wine_barrel_01", -6.45, 0, -3.75, 0], ["wine_barrel_01", -3.55, 0, -3.85, 40], ["planter_pot_clay", -3.9, 0, -2.95, 0, 1.3], ["tree_stump_01", 6.3, .1, -11.6, 0, .55], ["wooden_axe", 6.28, .53, -11.55, 30, 1, Vector3(0, 0, -28)], ["watering_can_metal_01", -4.35, 0, 1.6, 110, 1.3], ["rusted_spade_01", -4.4, .55, .8, 20, 1.1, Vector3(-9, 0, 0)], ["wooden_crate_01", -4.6, 0, 3.0, 82], ["wooden_ladder_02", 10.9, 0, 5.2, 200, 1.35], ["wooden_bucket_01", -.45, 0, -.45, 60, .85], ["painted_wooden_bench", -2.35, 0, -4.15, 0], ["metal_jug", -1.75, 0, -.4, 0, 1.2], ["plastic_crate_01", -10.1, 0, -8.7, 20, 1.2], ["old_tyre", 1.2, .12, 9.9, 0, 1.25, Vector3(-90, 0, 0)], ["old_tyre", 2.05, .12, 10.1, 60, 1.25, Vector3(-90, 0, 0)], ["fern_02", -6.9, 0, -13.2, 0, .6], ["wicker_basket_01", -4.45, .35, 3.05, 0],
		# balcony
		["painted_wooden_bench", -2.9, 2.9, -4.15, 0], ["planter_pot_clay", -5.8, 2.9, -2.85, 0], ["planter_pot_clay", 1.0, 2.9, -2.85, 0], ["painted_wooden_chair_02", 1.9, 2.9, -4.0, -20]]
	for d in L: inst(P, "props/" + d[0], Vector3(d[1], d[2], d[3]), d[4], d[5] if d.size() > 5 else 1.0, d[6] if d.size() > 6 else Vector3.ZERO)
	for q in [[1.2, 9.9], [2.05, 10.1], [-3.9, -2.95], [-5.8, -2.85, 3.0], [1.0, -2.85, 3.0]]: inst(P, "plants/marigolds", Vector3(q[0], (q[2] if q.size() > 2 else .1), q[1]), q[0] * 90, .8)
	for n in P.get_children():   # simple solid shapes for the big things only
		var k: String = n.scene_file_path.get_file().get_basename()
		if k in ["barrel_stove", "painted_wooden_cabinet", "vintage_day_bed", "wine_barrel_01", "electric_stove", "tree_stump_01", "painted_wooden_bench", "plastic_monobloc_chair_01", "painted_wooden_chair_01", "painted_wooden_chair_02", "painted_wooden_stool", "small_lpg_tank"]:
			var bb := AABB(); var first := true
			for mi in n.find_children("*", "MeshInstance3D", true, false):
				var tr := Transform3D.IDENTITY; var w: Node = mi
				while w != n: tr = w.transform * tr; w = w.get_parent()
				var b: AABB = tr * mi.get_aabb(); bb = b if first else bb.merge(b); first = false
			if k.contains("chair"): bb.size.y *= .5
			var sb := StaticBody3D.new(); sb.transform = n.transform; add(P, sb, k + "_solid"); add(sb, box(bb.size, bb.get_center()), "Shape")
		# small or indoor things: no sun shadow, and hidden when too far away to notice
		var indoors: bool = n.position.y < 2.5 and AABB(Vector3(-6.7, 0, -11.2), Vector3(9.4, 2.7, 6.4)).has_point(n.position)
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			var extent: float = mi.get_aabb().size.length() * n.scale.x
			if indoors or extent < 0.6: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if indoors or extent < 0.6: mi.visibility_range_end = 16.0 if indoors else 22.0
	# --- lamps
	for o in [["KitchenLamp", Vector3(1.15, 1.8, -7.35), Color(1, .74, .45), 1.1, 5.0], ["NorthWindowGlow", Vector3(.25, 1.75, -10.2), Color(.75, .85, 1), .5, 3.2], ["DoorGlow", Vector3(.4, 1.3, -5.6), Color(1, .93, .8), .5, 3.5], ["LivingLamp", Vector3(-4.5, 1.95, -6.7), Color(1, .78, .52), 1.0, 4.2], ["BedroomLamp", Vector3(-5.0, 1.95, -9.6), Color(1, .76, .5), .8, 3.0], ["PantryBulb", Vector3(-3.25, 2.1, -9.6), Color(1, .8, .5), .6, 2.4]]:
		var l := OmniLight3D.new(); l.position = o[1]; l.light_color = o[2]; l.light_energy = o[3]; l.omni_range = o[4]; l.light_specular = .2; add(house, l, o[0])
	# --- things to use
	var radio: Node3D = Node3D.new(); radio.position = Vector3(8.95, .78, -1.95); radio.rotation_degrees.y = -115; add(yard, radio, "Radio"); inst(radio, "props/radio"); scr(radio, "world/radio.gd")
	radio.interactable = usable(radio, "PROMPT_RADIO_OFF", Vector3(.45, .4, .3), Vector3(0, .15, 0)); radio.speaker = speaker(radio, "radio_tune.ogg", Vector3(0, .1, .1), -1, 2.2, 30)
	var use: Node3D = add(world, Node3D.new(), "Interactions")
	usable(use, "PROMPT_LOOK", Vector3(1.3, .9, .3), Vector3(-8.45, 1.6, -2.3), "MSG_SWEATER").name = "Sweater"; usable(use, "PROMPT_EAT", Vector3(.5, .25, .5), Vector3(1.15, .95, -7.35), "MSG_KHACHAPURI").name = "Khachapuri"; usable(use, "PROMPT_LOOK", Vector3(.3, .7, 1.7), Vector3(-2.2, 1.85, -8.97), "MSG_JARS").name = "Jars"
	usable(use, "PROMPT_LOOK", Vector3(.7, .9, 1.5), Vector3(-3.1, 1.0, -6.05), "MSG_PIANO").name = "Piano"; usable(use, "PROMPT_LOOK", Vector3(.1, .6, 1.4), Vector3(-2.7, 1.9, -6.02), "MSG_PHOTOS").name = "Photos"; usable(use, "PROMPT_LOOK", Vector3(1.3, 1.9, .5), Vector3(-5.82, 1.05, -8.1), "MSG_CRYSTAL").name = "GoodGlasses"; usable(use, "PROMPT_LOOK", Vector3(.6, 1.9, 1.05), Vector3(-4.3, 1.1, -9.97), "MSG_WARDROBE").name = "Wardrobe"
	usable(use, "PROMPT_OPEN", Vector3(1, 2.1, .25), Vector3(-1.5, 4, -4.6), "MSG_UPSTAIRS").name = "UpstairsDoor"; usable(use, "PROMPT_LOOK", Vector3(.5, .7, .9), Vector3(-2.92, .5, -10.5), "MSG_MARANI").name = "GrandfathersWine"; usable(use, "PROMPT_LOOK", Vector3(2.2, .5, .6), Vector3(1.2, .4, 12.75), "MSG_BENCH").name = "GateBench"; usable(use, "PROMPT_LOOK", Vector3(.9, .6, 1.9), Vector3(-1.88, .6, -6.02), "MSG_BED").name = "DayBed"
	# --- sound
	var am := Node.new(); scr(am, "world/ambience.gd"); add(world, am, "Ambience")
	for q in [["birds", "ambience_birds"], ["wind", "ambience_wind"], ["crickets", "ambience_crickets"]]:
		var a := AudioStreamPlayer.new(); a.stream = load("res://assets/audio/%s.ogg" % q[1]); a.autoplay = true; a.volume_db = -20; add(am, a, q[0].capitalize()); am.set(q[0], a)
	am.rooster = speaker(am, "rooster.wav", Vector3(-28, 1, 20), 4, 12, 120); am.rooster.name = "Rooster"; speaker(am, "hens.ogg", Vector3(-11.6, .5, -8.6), -4, 2.0, 22, true).name = "Hens"
	var z := Area3D.new(); z.collision_layer = 0; z.collision_mask = 2; add(world, z, "IndoorZone"); add(z, box(Vector3(9.1, 2.6, 6), Vector3(-1.95, 1.4, -8.1)), "Shape"); am.indoor_zone = z
	# --- invisible edge of the playable area
	var ed := StaticBody3D.new(); add(world, ed, "WorldEdge")
	for q in [[Vector3(1, 12, 80), Vector3(-37, 4, 0)], [Vector3(1, 12, 80), Vector3(37, 4, 0)], [Vector3(80, 12, 1), Vector3(0, 4, -22)], [Vector3(80, 12, 1), Vector3(0, 4, 23.6)]]: add(ed, box(q[0], q[1]))
	get_tree().root.add_child(world); await get_tree().process_frame; bake_navigation(); get_tree().root.remove_child(world); build_people()
	save(world, "res://scenes/village.tscn"); world.free()
	# --- main
	var main := Node3D.new(); main.name = "Main"; var v: Node = load("res://scenes/village.tscn").instantiate(); add(main, v)
	var pl: CharacterBody3D = load("res://scenes/player.tscn").instantiate(); pl.position = Vector3(3.95, .1, 14.6); pl.rotation_degrees.y = 6; add(main, pl)
	var hud: CanvasLayer = load("res://scenes/hud.tscn").instantiate(); hud.player = pl; add(main, hud); main.set_editable_instance(pl, true); hud.interactor = pl.get_node("Head/Camera/Interactor")
	var day := Day1.new(); day.player = pl; day.hud = hud; day.village = v; add(main, day, "Day1")
	var dbg := CanvasLayer.new(); dbg.layer = 5; scr(dbg, "debug/debug_tools.gd"); dbg.player = pl; add(main, dbg, "DebugTools"); var dl := Label.new(); dl.position = Vector2(12, 10); dl.add_theme_font_size_override("font_size", 16); dl.add_theme_constant_override("outline_size", 5); dl.add_theme_color_override("font_outline_color", Color.BLACK); add(dbg, dl, "Label")
	for c in main.get_children(): c.owner = main
	dl.owner = main
	var s := PackedScene.new(); s.pack(main); print("main ", error_string(ResourceSaver.save(s, "res://scenes/main.tscn"))); get_tree().quit()
