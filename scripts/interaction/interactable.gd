class_name Interactable
extends Area3D
## Put this (with a CollisionShape3D child) on anything the player can use.
## The player's Interactor finds it, shows `prompt_key`, and calls interact().
## Other nodes react by connecting to `interacted` - no need to edit this script.

signal interacted(player: Player)

@export var prompt_key := "PROMPT_LOOK"   ## translation key from content/strings.csv
@export var message_key := ""             ## optional line shown when used
@export var enabled := true:
	set(value):
		enabled = value
		collision_layer = 1 << 2 if value else 0   # switched off: do not hide what is behind it


func _init() -> void:
	collision_layer = 1 << 2 if enabled else 0   # layer 3 "interactable"
	collision_mask = 0
	monitoring = false


func interact(player: Player) -> void:
	if not enabled:
		return
	if message_key != "":
		get_tree().call_group("hud", "show_message", message_key)
	interacted.emit(player)
