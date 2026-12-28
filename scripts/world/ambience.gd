extends Node
## Birds and wind everywhere, quieter indoors, plus a rooster now and then.

@export var birds: AudioStreamPlayer
@export var wind: AudioStreamPlayer
@export var crickets: AudioStreamPlayer
@export var rooster: AudioStreamPlayer3D
@export var indoor_zone: Area3D
@export var birds_db := -9.0
@export var wind_db := -17.0

var _indoors := 0.0
var _inside := false


func _ready() -> void:
	indoor_zone.body_entered.connect(func(_b: Node3D) -> void: _inside = true)
	indoor_zone.body_exited.connect(func(_b: Node3D) -> void: _inside = false)
	process_mode = PROCESS_MODE_ALWAYS
	crickets.finished.connect(crickets.play)
	crickets.play()
	_crow_later()


func _process(delta: float) -> void:
	_indoors = move_toward(_indoors, 1.0 if _inside else 0.0, delta * 1.8)
	var night := smoothstep(20.0, 21.0, Game.minutes / 60.0)
	birds.volume_db = birds_db - 11.0 * _indoors - 40.0 * night
	crickets.volume_db = -22.0 - 9.0 * _indoors - 45.0 * (1.0 - night)
	wind.volume_db = wind_db - 16.0 * _indoors


func _crow_later() -> void:
	while is_inside_tree():
		await get_tree().create_timer(randf_range(25.0, 70.0)).timeout
		if is_inside_tree():
			if Game.minutes > 19.0 * 60.0:
				continue
			rooster.pitch_scale = randf_range(0.94, 1.05)
			rooster.play()
