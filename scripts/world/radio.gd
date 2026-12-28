extends Node3D
## Directional sound test: the tune comes from the radio's position in the yard.

@export var interactable: Interactable
@export var speaker: AudioStreamPlayer3D
@export var starts_on := true
var is_on := false


func _ready() -> void:
	interactable.interacted.connect(func(_p: Player) -> void: set_on(not is_on))
	set_on(starts_on)


func set_on(value: bool) -> void:
	is_on = value
	interactable.prompt_key = "PROMPT_RADIO_OFF" if is_on else "PROMPT_RADIO_ON"
	if is_on:
		speaker.play()
	else:
		speaker.stop()
