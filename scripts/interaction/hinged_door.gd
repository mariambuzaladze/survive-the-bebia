class_name HingedDoor
extends Node3D
## A door or gate leaf that swings around this node's origin.

@export var open_degrees := 100.0
@export var duration := 0.9
@export var open_sound: AudioStream
@export var close_sound: AudioStream
@export var blocker: CollisionShape3D
@export var interactable: Interactable
@export var speaker: AudioStreamPlayer3D

## Optional: asked before the player opens this door. Return false to keep it shut.
var gatekeeper: Callable
var is_open := false
var _closed_y := 0.0
var _tween: Tween


func _ready() -> void:
	add_to_group("doors")
	_closed_y = rotation.y
	interactable.interacted.connect(_on_interacted)


func _on_interacted(_player: Player) -> void:
	if not is_open and gatekeeper.is_valid() and not gatekeeper.call():
		return
	set_open(not is_open)


func set_open(value: bool) -> void:
	is_open = value
	interactable.prompt_key = "PROMPT_CLOSE" if is_open else "PROMPT_OPEN"
	blocker.disabled = true   # never crush the player while swinging
	if _tween:
		_tween.kill()
	_tween = create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	_tween.tween_property(self, "rotation:y", _closed_y + (deg_to_rad(open_degrees) if is_open else 0.0), duration)
	_tween.tween_callback(_finish)
	if is_open:
		_play(open_sound)


func is_swinging() -> bool:
	return _tween != null and _tween.is_running()


func _finish() -> void:
	if not is_open:
		_play(close_sound)
	# wait until nobody stands in the doorway before becoming solid again
	while is_inside_tree() and _player_is_touching():
		await get_tree().create_timer(0.2).timeout
	if is_inside_tree() and not _tween.is_running():
		blocker.disabled = false


func _player_is_touching() -> bool:
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = blocker.shape
	query.transform = blocker.global_transform
	query.collision_mask = 1 << 1 | 1 << 3   # player and people
	return not get_world_3d().direct_space_state.intersect_shape(query, 1).is_empty()


func _play(sound: AudioStream) -> void:
	speaker.stream = sound
	speaker.play()
