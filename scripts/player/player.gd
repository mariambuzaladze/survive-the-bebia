class_name Player
extends CharacterBody3D
## First-person body: walking, looking, footsteps.
## Reads only named input actions, so a touch joystick can later press the same
## actions (Input.action_press) and call add_look() for the camera.

@export var walk_speed := 2.7
@export var run_speed := 4.8
@export var jump_velocity := 3.6
@export var acceleration := 11.0
@export var max_step_height := 0.32
@export var mouse_sensitivity := 0.0016   ## radians per screen pixel, same in any window size
@export var head_bob := 0.022

const EYE_HEIGHT := 1.62
const STEP_LENGTH := 0.78

var controls_enabled := false:
	set(value):
		controls_enabled = value
		auto_walk = false
## Walk forward without holding a key. Laptops switch the touchpad off while a key
## is held ("disable while typing"), so this lets touchpad players walk and look at once.
var auto_walk := false
## True while somebody is talking to you: no walking, and the camera turns to `gaze`.
var frozen := false:
	set(value):
		frozen = value
		auto_walk = false
var gaze: Node3D
var gaze_height := 1.4
var seated := false
var _stand_at := Vector3.ZERO
var _seat_drop := 0.0
var _pitch := 0.0
var _distance := 0.0
var _last_step := 0
var _eye_offset := 0.0
var _gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")
var _steps: Dictionary = {}

@onready var head: Node3D = $Head
@onready var camera: Camera3D = $Head/Camera
@onready var _feet: AudioStreamPlayer = $Feet


func _ready() -> void:
	add_to_group("player")
	for kind in ["grass", "gravel", "wood"]:
		_steps[kind] = []
		for i in 5:
			_steps[kind].append(load("res://assets/audio/step_%s_%d.wav" % [kind, i]))


func _unhandled_input(event: InputEvent) -> void:
	if not controls_enabled or frozen or Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		return
	var motion := event as InputEventMouseMotion
	# Browsers occasionally report one huge bogus jump right after pointer lock.
	if motion and motion.screen_relative.length() < 400.0:
		add_look(motion.screen_relative * mouse_sensitivity)


## Turn the head. x = right, y = down, radians.
func add_look(amount: Vector2) -> void:
	rotate_y(-amount.x)
	_pitch = clampf(_pitch - amount.y, -1.45, 1.45)
	head.rotation.x = _pitch


func set_look(yaw: float, pitch: float) -> void:
	rotation.y = yaw
	_pitch = pitch
	head.rotation.x = pitch


## Sit on a seat marker (facing its -Z). `stand_up` puts you back at `leave`.
func sit(seat: Node3D, leave: Vector3) -> void:
	seated = true
	auto_walk = false
	velocity = Vector3.ZERO
	_stand_at = leave
	_seat_drop = 0.46
	collision_layer = 0
	global_position = seat.global_position
	set_look(seat.global_rotation.y, -0.35)


func stand_up() -> void:
	if seated:
		seated = false
		_seat_drop = 0.0
		collision_layer = 1 << 1
		global_position = _stand_at


## Name of whatever is in the middle of the view (for tests).
func interactor_hit() -> String:
	for ray in camera.find_children("*", "RayCast3D", true, false):
		if ray.is_colliding() and ray.get_collider():
			return String(ray.get_collider().get_path()).get_slice("Village/", 1)
	return ""


func wants_to_move() -> bool:
	return controls_enabled and not frozen and not seated and (auto_walk or Input.get_vector("move_left", "move_right", "move_forward", "move_back") != Vector2.ZERO)


func _look_at_gaze(delta: float) -> void:
	var to := gaze.global_position + Vector3.UP * gaze_height - camera.global_position
	var blend := 1.0 - exp(-6.0 * delta)
	set_look(lerp_angle(rotation.y, atan2(-to.x, -to.z), blend), lerpf(_pitch, atan2(to.y, Vector2(to.x, to.z).length()), blend))


func _physics_process(delta: float) -> void:
	if frozen and gaze and is_instance_valid(gaze):
		_look_at_gaze(delta)
	if seated:
		_update_head(global_position, delta)
		return
	var input := Vector2.ZERO
	var running := false
	if controls_enabled and not frozen:
		input = Input.get_vector("move_left", "move_right", "move_forward", "move_back")
		running = Input.is_action_pressed("run")
		if Input.is_action_just_pressed("auto_walk"):
			auto_walk = not auto_walk
		elif input.y != 0.0:
			auto_walk = false   # W or S takes over again
		if auto_walk:
			input = Vector2(input.x, -1.0).normalized()
		var stick := Input.get_vector("look_left", "look_right", "look_up", "look_down")
		if stick != Vector2.ZERO:
			add_look(stick * 2.4 * delta)
		if is_on_floor() and Input.is_action_just_pressed("jump"):
			velocity.y = jump_velocity
	var target := (basis * Vector3(input.x, 0, input.y)) * (run_speed if running else walk_speed)
	var blend := 1.0 - exp(-acceleration * delta * (1.0 if is_on_floor() else 0.25))
	velocity.x = lerpf(velocity.x, target.x, blend)
	velocity.z = lerpf(velocity.z, target.z, blend)
	if not is_on_floor():
		velocity.y -= _gravity * delta

	var before := global_position
	_try_step_up(delta)
	move_and_slide()
	_update_head(before, delta)


## Lifts the body over doorsteps and slabs that a capsule would bump into.
func _try_step_up(delta: float) -> void:
	var flat := Vector3(velocity.x, 0, velocity.z) * delta
	if not is_on_floor() or flat.length() < 0.001 or velocity.y > 0.0:
		return
	if not test_move(global_transform, flat):
		return
	var probe := flat.normalized() * maxf(flat.length(), 0.08)
	var raised := global_transform.translated(Vector3.UP * max_step_height)
	if test_move(global_transform, Vector3.UP * max_step_height) or test_move(raised, probe):
		return
	var hit := KinematicCollision3D.new()
	if not test_move(raised.translated(probe), Vector3.DOWN * max_step_height, hit):
		return
	if hit.get_normal().y < 0.7:
		return
	var rise := max_step_height + hit.get_travel().y
	if rise > 0.02:
		global_position += Vector3.UP * rise + probe * 0.5
		_eye_offset -= rise


func _update_head(before: Vector3, delta: float) -> void:
	_eye_offset = lerpf(_eye_offset, 0.0, 1.0 - exp(-12.0 * delta))
	var moved := Vector2(global_position.x - before.x, global_position.z - before.z).length()
	if is_on_floor():
		_distance += moved
	var phase := _distance / STEP_LENGTH
	var speed := clampf(moved / maxf(delta, 0.001) / walk_speed, 0.0, 1.3)
	head.position.y = EYE_HEIGHT - _seat_drop + _eye_offset - absf(sin(phase * PI)) * head_bob * speed
	if int(phase) != _last_step:
		_last_step = int(phase)
		if speed > 0.3:
			_play_step()


func _play_step() -> void:
	var kind := "grass"
	var from := global_position + Vector3.UP * 0.3
	var query := PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * 0.8, 1, [get_rid()])
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	var where := str(hit.collider.get_path()) if hit else ""
	if where.contains("/House/"):
		kind = "wood"
	elif absf(global_position.z - 17.2) < 2.6 or not where.contains("/Terrain/"):
		kind = "gravel"
	_feet.stream = _steps[kind].pick_random()
	_feet.pitch_scale = randf_range(0.9, 1.1)
	_feet.play()
