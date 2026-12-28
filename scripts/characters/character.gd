class_name Character
extends CharacterBody3D
## A person: walks along the navigation mesh, opens doors, looks at you, talks, holds things.
## Names, looks and voices live in content/characters.json; what they say in content/dialogue/.
## The story tells them what to do:  await bebia.walk_to("Stove");  bebia.play("stir")

signal talked_to(who: Character)

const TURN_SPEED := 6.0
const NATURAL_SPEED := {"bebia": 0.75, "tsiala": 0.95, "eteri": 0.9, "nodari": 1.25}

@export var id := "bebia"
@export var interactable: Interactable

var info := {}
var walking := false
var face_target: Node3D             ## keep the body turned to this
var can_talk := true:
	set(value):
		can_talk = value
		interactable.enabled = value

var _anim: AnimationPlayer
var _skeleton: Skeleton3D
var _look: HeadLook
var _head: MeshInstance3D
var _voice: AudioStreamPlayer3D
var _voices: Array[AudioStream] = []
var _pose := "idle"
var _once := ""
var _path: PackedVector3Array = []
var _path_index := 0
var _speed := 1.0
var _job := 0                       ## changes whenever new orders arrive, so old ones stop
var _yaw := 0.0
var _speaking := 0.0
var _syllable := 0.0
var _blink := 2.0
var _face := {"smile": 0.3}
var _shapes := {}
var _held: Node3D
var _held_name := ""
var _stuck := 0.0
var _ghost := false
var _seen: VisibleOnScreenNotifier3D
var _waited := 0.0                  ## seconds since the last pose
var _skipped := 0
var _posed_once := false
var arriving := false                ## on the way to a place, including the last step and turn
var _land := 3                       ## physics frames left to put the feet on the ground
var _player: Player


func _ready() -> void:
	add_to_group("characters")
	info = _people()[id]
	collision_layer = 1 << 3        # layer 4 "people": only the player collides with it
	collision_mask = 0
	_anim = find_children("*", "AnimationPlayer", true, false)[0]
	_skeleton = find_children("*", "Skeleton3D", true, false)[0]
	_head = find_child("Head", true, false) as MeshInstance3D
	_anim.playback_default_blend_time = 0.3
	# posing a person is the most expensive thing they do, so it happens by hand, see _process()
	_anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	_skeleton.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL
	_seen = VisibleOnScreenNotifier3D.new()
	_seen.aabb = AABB(Vector3(-0.8, -0.1, -0.8), Vector3(1.6, 2.1, 1.6))
	add_child(_seen)
	_look = HeadLook.new()
	_skeleton.add_child(_look)
	_voice = AudioStreamPlayer3D.new()
	_voice.position.y = 1.4
	_voice.unit_size = 2.5
	_voice.max_distance = 26.0
	_voice.volume_db = float(info.get("voice_db", -9.0))
	add_child(_voice)
	for i in 6:
		_voices.append(load("res://assets/audio/voice_%s_%d.wav" % [id, i]))
	interactable.interacted.connect(func(_p: Player) -> void: talked_to.emit(self))
	_yaw = rotation.y
	_play(_pose)


static func _people() -> Dictionary:
	return (load("res://content/characters.json") as JSON).data


func display_name() -> String:
	return Dialogue.text(info["name"])


# --- orders ---------------------------------------------------------------

## Walk to a Marker3D in the "Places" node (or a position). Returns true on arrival,
## false if somebody gave new orders on the way.
func walk_to(where: Variant, speed := 0.0, tolerance := 0.12) -> bool:
	_job += 1
	arriving = true
	var job := _job
	var place := _place(where)
	var goal: Vector3 = place.global_position if place else where
	face_target = null
	_speed = speed if speed > 0.0 else float(info.get("speed", 0.9))
	_path = NavigationServer3D.map_get_path(get_world_3d().navigation_map, global_position, goal, true)
	_path_index = 1
	walking = _path.size() > 1
	while walking and job == _job:
		if Vector2(global_position.x - goal.x, global_position.z - goal.z).length() <= tolerance:
			walking = false
			break
		await get_tree().physics_frame
	if job != _job:
		return false
	walking = false
	if place and _flat_distance(goal) < 1.3:      # the last step onto a bench or up to a counter
		var slide := create_tween()
		slide.tween_property(self, "global_position", Vector3(goal.x, global_position.y, goal.z), _flat_distance(goal) / 0.9 + 0.05)
		await slide.finished
		if job != _job:
			return false
	if place:
		_yaw = place.global_rotation.y
	arriving = false
	return true


## Come up to the player, wherever they go. Gives up after `patience` seconds.
func approach_player(speed := 1.5, distance := 1.35, patience := 25.0) -> bool:
	_job += 1
	var job := _job
	var started := Time.get_ticks_msec()
	_speed = speed
	face_target = null
	while job == _job:
		if _flat_distance(_player_node().global_position) <= distance and absf(_player.global_position.y - global_position.y) < 1.2:
			walking = false
			face_target = _player
			return true
		if (Time.get_ticks_msec() - started) / 1000.0 > patience:
			walking = false
			return false
		_path = NavigationServer3D.map_get_path(get_world_3d().navigation_map, global_position, _player.global_position, true)
		_path_index = 1
		walking = _path.size() > 1
		await get_tree().create_timer(0.35).timeout
	return false


## Repeat a list of [place, animation, seconds] until new orders arrive.
func routine(steps: Array) -> void:
	await get_tree().process_frame
	var i := 0
	while true:
		var step: Array = steps[i % steps.size()]
		if not await walk_to(step[0]):
			return
		var job := _job
		play(step[1])
		await get_tree().create_timer(step[2]).timeout
		if job != _job:
			return
		i += 1


func stop() -> void:
	_job += 1
	arriving = false
	walking = false


func teleport(where: Variant) -> void:
	stop()
	var place := _place(where)
	global_position = place.global_position if place else where
	if place:
		_yaw = place.global_rotation.y
		rotation.y = _yaw
	_land = 3


## Keep doing this animation while standing or sitting.
func play(pose: String) -> void:
	_pose = pose
	_once = ""


## Do this animation once, then go back to what you were doing.
func gesture(clip: String) -> void:
	if _anim.has_animation(clip):
		_once = clip
		_anim.play(clip, 0.25)
		await get_tree().create_timer(_anim.get_animation(clip).length).timeout
		if _once == clip:
			_once = ""


func face(preset: String) -> void:
	_face = {"happy": {"smile": 1.0, "brow_up": 0.25}, "warm": {"smile": 0.7}, "stern": {"frown": 0.75}, "shocked": {"brow_up": 1.0, "open": 0.35},
		"sad": {"frown": 0.35, "brow_up": 0.7}, "curious": {"brow_up": 0.8, "smile": 0.35}}.get(preset, {"smile": 0.3})


func hold(model: String) -> void:
	if model == _held_name:
		return
	_held_name = model
	if _held:
		_held.queue_free()
		_held = null
	if model == "":
		return
	var grip: Dictionary = info.get("grips", {}).get(model, _people()["grips"].get(model, {}))
	var hand := BoneAttachment3D.new()
	hand.bone_name = grip.get("bone", "hand_r")
	_skeleton.add_child(hand)
	var thing: Node3D = load("res://assets/models/story/%s.glb" % model).instantiate()
	var p: Array = grip.get("position", [0, 0, 0])
	var r: Array = grip.get("rotation", [0, 0, 0])
	thing.position = Vector3(p[0], p[1], p[2])
	thing.rotation_degrees = Vector3(r[0], r[1], r[2])
	hand.add_child(thing)
	_held = hand


## Mumble and move the mouth for as long as it takes to say this text.
func speak(line: String) -> void:
	_speaking = clampf(line.length() * 0.045, 0.6, 4.0)


func hush() -> void:
	_speaking = 0.0


# --- every frame ------------------------------------------------------------

func _physics_process(delta: float) -> void:
	if _land > 0:
		_land -= 1
		global_position.y = _ground_height()
	if walking:
		_step(delta)
	elif face_target:
		var to := face_target.global_position - global_position
		if absf(angle_difference(_yaw, atan2(to.x, to.z))) > 0.45 and not _pose.begins_with("sit"):
			_yaw = atan2(to.x, to.z)
	rotation.y = lerp_angle(rotation.y, _yaw, 1.0 - exp(-TURN_SPEED * delta))
	_make_way(delta)


func _process(delta: float) -> void:
	_animate()
	var p := _player_node()
	var near := _flat_distance(p.global_position) < 5.5
	_look.target = p.global_position + Vector3.UP * 1.5
	_look.weight = 1.0 if (near or face_target) and _pose not in ["stir", "phone"] else 0.0
	_mumble(delta)
	# in view: every frame when close, less often further away; out of view: not at all
	_waited += delta
	_skipped += 1
	var away := _flat_distance(p.global_position)
	if _posed_once and (not _seen.is_on_screen() or _skipped < (1 if away < 7.0 else (2 if away < 16.0 else 4))):
		return
	_posed_once = true
	_anim.advance(_waited)
	_express(_waited)
	_skeleton.advance(_waited)
	_waited = 0.0
	_skipped = 0


func _step(delta: float) -> void:
	if _path_index >= _path.size():
		walking = false
		return
	var next := _path[_path_index]
	var to := next - global_position
	to.y = 0.0
	if to.length() < 0.06:
		_path_index += 1
		return
	if _wait_for_door(to.normalized()):
		_play(_pose)
		return
	_yaw = atan2(to.x, to.z)
	var turned := absf(angle_difference(rotation.y, _yaw))
	var move := to.normalized() * minf(_speed * delta * clampf(1.4 - turned, 0.1, 1.0), to.length())
	# do not walk over the player: wait a moment, then squeeze past
	var gap := _player_node().global_position - global_position
	if not _ghost and Vector2(gap.x, gap.z).length() < 0.62 and move.dot(gap) > 0.0 and absf(gap.y) < 1.0:
		_stuck += delta
		if _stuck > 0.9:
			_set_ghost(true)
		return
	global_position += move
	global_position.y = move_toward(global_position.y, _ground_height(), delta * 2.0)


func _ground_height() -> float:
	var from := global_position + Vector3.UP * 0.4
	var query := PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * 1.4, 1)
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	return hit.position.y if hit else global_position.y


func _wait_for_door(direction: Vector3) -> bool:
	for door: HingedDoor in get_tree().get_nodes_in_group("doors"):
		if door.is_open and not door.is_swinging():
			continue
		var to: Vector3 = door.interactable.global_position - global_position
		to.y = 0.0
		if to.length() < 1.15 and to.normalized().dot(direction) > 0.35:
			if not door.is_open:
				door.set_open(true)
			return true
	return false


## If the player keeps pushing against somebody (a narrow door, a corner), let them through.
func _make_way(delta: float) -> void:
	var gap := _flat_distance(_player_node().global_position)
	if _ghost:
		if gap > 0.75:
			_set_ghost(false)
	elif not walking:
		_stuck = _stuck + delta if gap < 0.68 and _player.wants_to_move() else 0.0
		if _stuck > 0.35:
			_set_ghost(true)


func _set_ghost(value: bool) -> void:
	_ghost = value
	_stuck = 0.0
	collision_layer = 0 if value else 1 << 3


func _animate() -> void:
	var carrying := _held_name in ["plate", "sweater_folded"]
	if walking:
		_play("walk_carry" if carrying else "walk", clampf(_speed / NATURAL_SPEED[id], 0.6, 2.2))
	elif _once == "":
		_play("offer" if carrying else _pose)


func _play(clip: String, speed := 1.0) -> void:
	_anim.speed_scale = speed
	if _anim.current_animation != clip and _anim.has_animation(clip):
		_anim.play(clip)


func _mumble(delta: float) -> void:
	if _speaking <= 0.0:
		return
	_speaking -= delta
	_syllable -= delta
	if _syllable <= 0.0:
		_syllable = randf_range(0.12, 0.2) if randf() < 0.86 else 0.38
		_voice.stream = _voices.pick_random()
		_voice.pitch_scale = randf_range(0.92, 1.1)
		_voice.play()


func _express(delta: float) -> void:
	if not _head:
		return
	var goal := _face.duplicate()
	_blink -= delta
	if _blink < 0.13:
		goal["blink"] = 1.0
		if _blink < 0.0:
			_blink = randf_range(1.8, 5.0)
	if _speaking > 0.0:
		goal["open"] = 0.15 + 0.65 * absf(sin(Time.get_ticks_msec() * 0.0125))
	for shape in ["blink", "smile", "open", "brow_up", "frown"]:
		var speed := 16.0 if shape in ["blink", "open"] else 3.5
		var value: float = move_toward(_shapes.get(shape, 0.0), goal.get(shape, 0.0), delta * speed)
		if value != _shapes.get(shape, -1.0):
			_shapes[shape] = value
			_head.set("blend_shapes/" + shape, value)


func distance_to_player() -> float:
	return _flat_distance(_player_node().global_position)


func _flat_distance(to: Vector3) -> float:
	return Vector2(global_position.x - to.x, global_position.z - to.z).length() + (3.0 if absf(global_position.y - to.y) > 1.6 else 0.0)


func _player_node() -> Player:
	if not _player:
		_player = get_tree().get_first_node_in_group("player")
	return _player


func _place(where: Variant) -> Node3D:
	if where is Node3D:
		return where
	if where is String:
		return get_tree().get_first_node_in_group("places").get_node(where)
	return null
