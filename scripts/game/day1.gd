class_name Day1
extends Node
## The story of Day 1. Each chapter is one function that runs from top to bottom and
## `await`s what the player does, so it reads like a script. To change what people SAY,
## edit content/dialogue/day1.json; to change WHAT HAPPENS, edit here.

const CHAPTERS := ["arrival", "meal", "unpack", "errand", "signal", "free", "supper"]
## [earliest time, time stops here until the chapter is over, game minutes per second]
const HOURS := {
	"arrival": [11.67, 12.0, 0.25], "meal": [12.1, 13.0, 0.3], "unpack": [13.1, 13.6, 0.3], "errand": [13.7, 15.5, 0.3],
	"signal": [16.5, 17.9, 0.4], "free": [18.0, 20.3, 1.0], "supper": [20.8, 21.7, 0.35]}

@export var player: Player
@export var hud: Hud
@export var village: Node3D

var running := false
var busy := false                   ## a conversation or a little scene is going on
var bebia: Character
var tsiala: Character
var nodari: Character
var eteri: Character
var gate: HingedDoor
var signal_strength := -1.0         ## 0..100 while the phone is loading, -1 = not looking
var _use := {}                      ## story interactables by name
var _things: Node3D                 ## plates, jars and so on
var _seconds := 0.0
var _tsiala_called := false
var _gate_scene := false


func _ready() -> void:
	for who: Character in get_tree().get_nodes_in_group("characters"):
		set(who.id, who)
		who.talked_to.connect(_on_talked_to)
	gate = village.get_node("Yard/Gate")
	_things = village.get_node("Story")
	for i in _things.find_children("*", "Interactable", true, false):
		_use[i.name] = i
		i.enabled = false
	hud.play_pressed.connect(_on_play)
	_people_at_home()


func _on_play(continue_game: bool) -> void:
	if running or not hud.story_enabled:
		return
	if not (continue_game and Game.load_game()):
		Game.reset()
	running = true
	_run()


func _run() -> void:
	var i := maxi(CHAPTERS.find(Game.chapter), 0)
	if i > 0:
		_restore(CHAPTERS[i])
	while i < CHAPTERS.size():
		Game.chapter = CHAPTERS[i]
		Game.save_game()
		await call("_" + CHAPTERS[i])
		i += 1
	Game.delete_save()
	running = false


func _process(delta: float) -> void:
	if not running or not HOURS.has(Game.chapter):
		return
	_seconds += delta
	var h: Array = HOURS[Game.chapter]
	if Game.minutes < h[0] * 60.0:
		Game.minutes = move_toward(Game.minutes, h[0] * 60.0, 40.0 * delta)
	elif not Dialogue.active and Game.minutes < h[1] * 60.0:
		Game.minutes = move_toward(Game.minutes, h[1] * 60.0, h[2] * delta)
	_neighbours_notice()


# --- chapters ---------------------------------------------------------------

func _arrival() -> void:
	Game.set_objective("OBJ_GATE")
	bebia.hold("broom")
	bebia.routine([["Sweep1", "sweep", 9.0], ["Sweep2", "sweep", 8.0]])
	await until(func() -> bool: return player.global_position.z < 11.7)
	bebia.hold("")
	bebia.face("happy")
	bark("bebia_sees_you")
	while not await bebia.approach_player(1.9, 1.15):
		pass
	await _gesture_and_talk(bebia, "greet", "welcome")


func _meal() -> void:
	Game.set_objective("OBJ_SIT")
	gate.gatekeeper = _ask_at_gate
	if gate.is_open:
		gate.set_open(false)
	_go_and("Serve", "idle", 1.15)
	_use["KitchenSeat"].enabled = true
	var seat := await _wait_with_reminders(_use["KitchenSeat"], "bebia_come_eat", 17.0)
	_use["KitchenSeat"].enabled = false
	_interaction("Khachapuri").enabled = false
	player.sit(seat.get_node("Marker"), place("KitchenLeave").global_position)
	await _bebia_serves("Serve", "khachapuri_slice", 4)
	await talk(bebia, "meal_start")
	Game.set_objective("OBJ_EAT")
	await _eat_khachapuri()
	if not Game.check("refused_food"):
		Game.set_flag("ate")
		await _hide_or_eat()
		await _eat_khinkali()
	await talk(bebia, "meal_done")
	hud.set_seat_action("")
	_clear_plate()
	Game.set_objective("")
	player.stand_up()
	_interaction("Khachapuri").enabled = true


func _unpack() -> void:
	Game.set_objective("OBJ_UNPACK")
	gate.gatekeeper = _ask_at_gate
	_kitchen_routine()
	_use["Bag"].enabled = true
	await _wait_with_reminders(_use["Bag"], "bebia_come_unpack", 40.0)
	_use["Bag"].enabled = false
	hud.sound("phone_buzz")
	await talk(null, "unpack")


func _errand() -> void:
	gate.gatekeeper = _ask_at_gate
	if not Game.check("knows_errand"):
		Game.set_objective("OBJ_ASK")
		_kitchen_routine()
		await until(func() -> bool: return Game.check("knows_errand"))   # set in _on_talked_to
	Game.set_objective("OBJ_JAR")
	_use["GreenJar"].enabled = true
	_use["RedJar"].enabled = true
	bebia.routine([["Sweep1", "idle", 6.0], ["Garden", "stir", 7.0], ["Sweep2", "idle", 6.0]])
	for colour in ["Green", "Red"]:
		if not _use[colour + "Jar"].interacted.is_connected(_take_jar):
			_use[colour + "Jar"].interacted.connect(_take_jar.bind(colour).unbind(1))
	await until(func() -> bool: return Game.check("jar_green") or Game.check("jar_red"))
	Game.set_objective("OBJ_DELIVER")
	await until(func() -> bool: return Game.check("errand_done") and not busy)
	hud.show_message("MSG_TIME_FLIES")


func _signal() -> void:
	gate.gatekeeper = Callable()
	Game.set_objective("OBJ_SIGNAL")
	if nodari.distance_to_player() > 14.0:
		nodari.teleport("Spring")
	else:
		nodari.walk_to("Spring")
	_yard_routine()
	_use["SignalSpot"].enabled = true
	await _use["SignalSpot"].interacted
	await until(func() -> bool: return not busy)
	_use["SignalSpot"].enabled = false
	Game.set_objective("OBJ_HOLD_PHONE")
	await _load_messages()
	hud.sound("phone_buzz")
	await talk(null, "messages")
	hud.show_phone(false)


func _free() -> void:
	gate.gatekeeper = Callable()
	Game.set_objective("OBJ_FREE")
	if nodari.global_position.distance_to(place("Spring").global_position) > 2.0:
		nodari.walk_to("Spring")
	var shouts := [19.4, 19.85]
	_yard_routine()
	while true:
		await get_tree().create_timer(0.25).timeout
		if busy:
			continue
		if _in_yard():
			return
		if not shouts.is_empty() and Game.minutes > shouts[0] * 60.0:
			shouts.pop_front()
			bebia.walk_to("GateInside", 1.3)
			bark("bebia_shout_evening")
		if Game.minutes >= 20.25 * 60.0:
			if await bebia.approach_player(2.1, 1.3, 40.0) and not busy:
				await talk(bebia, "fetch_late")
				return


func _supper() -> void:
	gate.gatekeeper = Callable()
	Game.set_objective("OBJ_SUPPER")
	_things.get_node("Supper").show()
	_go_and("BebiaSupper", "sit", 1.4)
	_use["SupperSeat"].enabled = true
	await _use["SupperSeat"].interacted
	_use["SupperSeat"].enabled = false
	busy = true
	player.sit(_use["SupperSeat"].get_node("Marker"), place("SupperLeave").global_position)
	await until(func() -> bool: return not bebia.arriving)
	await seconds(0.5)
	bebia.play("sit")
	await talk(bebia, "supper", "sit")
	player.stand_up()
	Game.set_objective("OBJ_BED")
	Game.minutes = maxf(Game.minutes, 21.6 * 60.0)
	bebia.face("warm")
	_use["Bed"].enabled = true
	await _use["Bed"].interacted
	_use["Bed"].enabled = false
	player.frozen = true
	await hud.fade(true, 1.6)
	await talk(null, "goodnight")
	player.frozen = true
	hud.sound("day_end")
	hud.show_day_end()


# --- scenes inside the chapters ----------------------------------------------

func _bebia_serves(where: String, model: String, amount: int) -> void:
	bebia.hold("plate")
	await bebia.walk_to(where, 1.4)
	bebia.face_target = player
	bebia.play("offer")
	await seconds(0.7)
	bebia.hold("")
	_clear_plate()
	var plate: Node3D = _things.get_node("Plate")
	plate.show()
	for i in amount:
		var piece: Node3D = load("res://assets/models/story/%s.glb" % model).instantiate()
		if model == "khinkali":
			piece.position = Vector3(cos(i * TAU / amount), 0, sin(i * TAU / amount)) * 0.052 + Vector3.UP * 0.006
			piece.rotation.y = i * 1.3
		else:
			piece.position = Vector3(cos(i * TAU / 4), 0, sin(i * TAU / 4)) * 0.006
			piece.rotation.y = -i * TAU / 4
		piece.add_to_group("food")
		plate.add_child(piece)
	hud.sound("bite_0")
	bebia.play("idle")


## Eat until two pieces are left. Getting up without a single bite is possible, but discussed.
func _eat_khachapuri() -> void:
	hud.set_seat_action("PROMPT_BITE")
	hud.show_message("MSG_EAT_HOW")
	var reminder := 9.0
	while _pieces() > 2:
		var action := await _plate_or_stand(reminder)
		if action == "eat":
			_eat_piece()
			await seconds(0.55)
		elif action == "stand" and _pieces() == 4:
			await talk(bebia, "meal_leaving")
			if Game.check("refused_food"):
				hud.set_seat_action("")
				return
		elif action == "":
			bark("bebia_watching_you_eat")
			reminder = 14.0


## Bebia turns to the stove. E now slips a piece into your pocket - unless she looks round.
func _hide_or_eat() -> void:
	await talk(bebia, "meal_khinkali")
	hud.set_seat_action("")
	await bebia.walk_to("Stove", 1.3)
	bebia.play("stir")
	await seconds(0.5)
	hud.show_message("MSG_HIDE_HOW")
	hud.set_seat_action("PROMPT_HIDE")
	var time := 0.0
	var glance := randf_range(3.2, 4.6)
	var watching := false
	var hidden := 0
	while time < 8.5 and _pieces() > 0:
		await get_tree().process_frame
		time += get_process_delta_time()
		if not watching and time > glance and time < glance + 1.9:
			watching = true
			bebia.play("idle")
			bebia.face_target = player
			bark("bebia_glance")
		elif watching and time >= glance + 1.9:
			watching = false
			bebia.face_target = null
			bebia.teleport("Stove")
			bebia.play("stir")
		if Input.is_action_just_pressed("interact"):
			_remove_piece()
			hidden += 1
			if watching and time > glance + 0.35:
				Game.set_flag("caught_hiding")
				break
			hud.show_message("MSG_HIDDEN")
	hud.set_seat_action("")
	if Game.check("caught_hiding"):
		await talk(bebia, "caught_hiding")
	elif hidden > 0:
		Game.set_flag("hid_khachapuri")


func _eat_khinkali() -> void:
	bebia.face_target = null
	await _bebia_serves("Serve", "khinkali", 3)
	await talk(bebia, "meal_more")
	var leave := 0 if Game.check("eats_all") else (2 if Game.check("eats_one") else 3)
	hud.set_seat_action("PROMPT_BITE" if leave < 3 else "")
	while _pieces() > leave:
		if await _plate_or_stand(12.0) == "eat":
			_eat_piece()
			await seconds(0.55)
		else:
			bark("bebia_watching_you_eat")
	await seconds(0.4)


## What the player does next at the table: "eat", "stand" or "" when nothing happens for a while.
func _plate_or_stand(timeout: float) -> String:
	await seconds(0.15)   # the key press that closed the conversation does not count
	var end := _seconds + timeout
	while _seconds < end:
		await get_tree().process_frame
		if Input.is_action_just_pressed("interact"):
			return "eat"
		if Input.is_action_just_pressed("jump"):
			return "stand"
	return ""


func _load_messages() -> void:
	hud.show_phone(true)
	signal_strength = 0.0
	var interrupted := false
	var spot := place("SignalSpot").global_position
	while signal_strength < 100.0:
		await get_tree().process_frame
		var here := Vector2(player.global_position.x - spot.x, player.global_position.z - spot.z).length() < 2.3
		hud.show_signal(signal_strength, here)
		if busy or not here:
			continue
		signal_strength += get_process_delta_time() * 5.5
		if signal_strength > 38.0 and not interrupted:
			interrupted = true
			bark("bebia_shout_spring")
			_sweater_at_spring()
	signal_strength = -1.0
	hud.show_signal(-1.0, true)
	await until(func() -> bool: return not busy)


func _sweater_at_spring() -> void:
	if bebia.global_position.distance_to(place("GateInside").global_position) > 5.0:
		bebia.teleport("GateInside")
	bebia.hold("" if Game.check("wearing_sweater") else "sweater_folded")
	if await bebia.approach_player(2.2, 1.3, 30.0) and not busy:
		await talk(bebia, "spring_with_sweater" if Game.check("wearing_sweater") else "spring_no_sweater")
	bebia.hold("")
	_yard_routine()


func _phone_puzzle() -> void:
	busy = true
	while not Game.check("phone_picture_ok"):
		await talk(eteri, "phone_picture", "phone")
	while not Game.check("phone_sound_ok"):
		await talk(eteri, "phone_sound", "phone")
	await talk(eteri, "phone_fixed", "phone_far")
	hud.show_message("MSG_CHURCHKHELA")


# --- people reacting -----------------------------------------------------------

func _on_talked_to(who: Character) -> void:
	if busy or Dialogue.active or not running:
		return
	var chapter := Game.chapter
	match who.id:
		"bebia":
			if chapter == "meal":
				await talk(bebia, "talk_hungry")
			elif chapter == "unpack":
				bark("bebia_come_unpack")
			elif chapter == "errand" and not Game.check("knows_errand"):
				await talk(bebia, "ask_signal")
				Game.set_flag("knows_errand")
			elif chapter == "errand" and not Game.check("errand_done"):
				bark("bebia_take_jar")
			elif chapter in ["errand", "signal", "free"]:
				await talk(bebia, "bebia_afternoon")
				if chapter != "errand":
					_yard_routine()
		"tsiala":
			await talk(tsiala, "tsiala_again" if Game.check("met_tsiala") else "tsiala_questions", "sit_seeds")
		"nodari":
			await talk(nodari, "nodari_again" if Game.check("met_nodari") else "nodari")
		"eteri":
			await _talk_to_eteri()


func _talk_to_eteri() -> void:
	if not (Game.check("jar_green") or Game.check("jar_red")):
		return
	if Game.check("helped_eteri"):
		await talk(eteri, "eteri_after")
	else:
		busy = true
		await talk(eteri, "eteri_again" if Game.check("met_eteri") else "eteri", "phone")
		if Game.check("helping_eteri"):
			await _phone_puzzle()
		busy = false


## Neighbours start talking on their own when you come close for the first time.
func _neighbours_notice() -> void:
	if busy or Dialogue.active or player.global_position.z < 13.0:
		return
	if not Game.check("met_tsiala"):
		var d := tsiala.distance_to_player()
		if d < 2.7:
			_on_talked_to(tsiala)
		elif d < 8.0 and not _tsiala_called:
			_tsiala_called = true
			tsiala.face("curious")
			bark("tsiala_call")
		elif _tsiala_called and d > 11.0 and not Game.check("ignored_tsiala"):
			Game.set_flag("ignored_tsiala")
			bark("tsiala_ignored")
	if Game.chapter == "errand" and not Game.check("met_eteri") and eteri.distance_to_player() < 2.4:
		_on_talked_to(eteri)
	if Game.chapter in ["signal", "free"] and not Game.check("met_nodari") and nodari.distance_to_player() < 2.3:
		_on_talked_to(nodari)


## Asked by the gate before it opens. Bebia hurries over and wants to know where you are going.
func _ask_at_gate() -> bool:
	if not running or player.global_position.z > 12.0 or _gate_scene or busy:
		return not running or player.global_position.z > 12.0
	var chapter := Game.chapter
	if chapter == "meal":
		_gate_talk("gate_hungry", false)
	elif chapter == "unpack" or (chapter == "errand" and not Game.check("knows_errand")):
		bark("bebia_come_unpack")
	elif chapter == "errand" and not (Game.check("jar_green") or Game.check("jar_red")):
		_gate_talk("gate_no_jar", false)
	elif chapter == "errand" and not Game.check("asked_at_gate"):
		_gate_talk("gate_sweater", true)
	else:
		return true
	return false


func _gate_talk(id: String, open_after: bool) -> void:
	_gate_scene = true
	hud.show_line(Dialogue.next_bark("bebia_come_eat") if id == "gate_hungry" else Dialogue.next_bark("bebia_shout_spring"))
	if open_after:
		bebia.hold("sweater_folded")
	if await bebia.approach_player(2.3, 1.3, 20.0) and not busy:
		await talk(bebia, id)
		if open_after:
			Game.set_flag("asked_at_gate")
			gate.set_open(true)
	bebia.hold("")
	_gate_scene = false
	if Game.chapter == "meal":
		_go_and("Serve", "idle", 1.4)
	else:
		_yard_routine()


# --- small helpers ----------------------------------------------------------------

## A conversation: the player stops and looks at the speaker until it is over.
func talk(who: Character, id: String, pose_after := "idle") -> void:
	var was_busy := busy
	busy = true
	if who:
		who.stop()
		who.face_target = player
		player.gaze = who
		player.gaze_height = 0.95 if pose_after.begins_with("sit") else 1.2
	else:
		player.gaze = null
	player.frozen = true
	await Dialogue.play(id)
	player.frozen = false
	if who:
		who.play(pose_after)
		who.face("")
		who.hush()
	busy = was_busy


func _gesture_and_talk(who: Character, clip: String, id: String) -> void:
	busy = true
	who.stop()
	who.face_target = player
	player.gaze = who
	player.gaze_height = 1.2
	player.frozen = true
	who.gesture(clip)
	await seconds(1.5)
	await talk(who, id)
	busy = false


## A remark in passing: subtitle and voice, nobody has to stop.
func bark(list: String) -> void:
	hud.show_line(Dialogue.next_bark(list))


func place(nm: String) -> Node3D:
	return village.get_node("Places/" + nm)


func until(condition: Callable) -> void:
	while not condition.call():
		await get_tree().process_frame


func seconds(time: float) -> void:
	var end := _seconds + time
	while _seconds < end:
		await get_tree().process_frame


## Waits until the player uses `target`; meanwhile bebia calls, and finally comes to fetch them.
func _wait_with_reminders(target: Interactable, remarks: String, pause: float) -> Interactable:
	var used := [false]
	target.interacted.connect(func(_p: Player) -> void: used[0] = true, CONNECT_ONE_SHOT)
	var next := _seconds + pause
	var called := 0
	while not used[0]:
		await get_tree().process_frame
		if busy or _gate_scene:
			next = maxf(next, _seconds + pause * 0.6)
		elif _seconds > next:
			called += 1
			next = _seconds + pause
			if called % 4 == 0 and Game.chapter == "meal" and bebia.distance_to_player() > 4.0:
				await bebia.approach_player(1.6, 1.3, 15.0)
				if not used[0]:
					bark(remarks)
				_go_and("Serve", "idle", 1.3)
			else:
				bark(remarks)
	return target


func _go_and(where: String, pose: String, speed := 0.0) -> void:
	if await bebia.walk_to(where, speed):
		bebia.play(pose)


func _kitchen_routine() -> void:
	bebia.routine([["Stove", "stir", 12.0], ["Serve", "idle", 5.0]])


func _yard_routine() -> void:
	bebia.routine([["Garden", "stir", 8.0], ["Sweep2", "idle", 6.0], ["Sweep1", "idle", 6.0]])


func _take_jar(colour: String) -> void:
	if Game.check("errand_done"):
		return
	var other := "Red" if colour == "Green" else "Green"
	Game.set_flag("jar_" + colour.to_lower())
	Game.set_flag("jar_" + other.to_lower(), false)
	_use[colour + "Jar"].enabled = false
	_use[colour + "Jar"].get_parent().hide()
	_use[other + "Jar"].enabled = true
	_use[other + "Jar"].get_parent().show()
	hud.sound("objective")
	hud.show_message("MSG_JAR_" + colour.to_upper())


func _pieces() -> int:
	return get_tree().get_node_count_in_group("food")


func _eat_piece() -> void:
	_remove_piece()
	Game.add("bites")
	hud.sound("bite_%d" % (Game.count("bites") % 3))


func _remove_piece() -> void:
	var food := get_tree().get_nodes_in_group("food")
	if not food.is_empty():
		food[-1].remove_from_group("food")
		food[-1].queue_free()


func _clear_plate() -> void:
	while _pieces() > 0:
		_remove_piece()
	_things.get_node("Plate").hide()


func _interaction(nm: String) -> Interactable:
	return village.get_node("Interactions/" + nm)


func _in_yard() -> bool:
	return player.global_position.z < 11.0 and absf(player.global_position.x) < 14.0


func _people_at_home() -> void:
	tsiala.teleport("TsialaBench")
	tsiala.play("sit_seeds")
	eteri.teleport("EteriGate")
	eteri.hold("phone")
	eteri.play("phone")
	nodari.teleport("NodariCar")


## Continue a saved day: put everybody where the chapter begins.
func _restore(chapter: String) -> void:
	var spots := {"meal": ["Welcome", "Sweep1"], "unpack": ["KitchenLeave", "Stove"], "errand": ["Bedroom", "Stove"],
		"signal": ["EteriTalk", "Garden"], "free": ["SignalSpot", "Garden"], "supper": ["GateInside", "Garden"]}
	var at := place(spots[chapter][0])
	player.global_position = at.global_position + Vector3.UP * 0.05
	player.set_look(at.global_rotation.y, 0.0)
	bebia.teleport(spots[chapter][1])
	if chapter in ["signal", "free", "supper"]:
		gate.set_open(true)
		nodari.teleport("Spring")


## Read by tests/browser_test.mjs through ?trace=1
func debug_state() -> Dictionary:
	var at := func(c: Character) -> Array: return [snappedf(c.global_position.x, 0.1), snappedf(c.global_position.z, 0.1)]
	return {"chapter": Game.chapter, "time": Game.clock(), "objective": Game.objective, "talk": Dialogue.current_id if Dialogue.active else "",
		"options": Dialogue.options.size(), "busy": busy, "seated": player.seated, "food": _pieces(), "signal": snappedf(signal_strength, 1.0),
		"bebia": at.call(bebia), "bebia_yaw": snappedf(rad_to_deg(bebia.rotation.y), 1.0), "nodari": at.call(nodari), "flags": Game.flags, "end": hud.day_ended}
