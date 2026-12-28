class_name Interactor
extends RayCast3D
## Sits under the player's camera and looks for Interactables.

signal focus_changed(target: Interactable)

@export var player: Player
var current: Interactable


func _physics_process(_delta: float) -> void:
	var hit := get_collider() as Interactable if is_colliding() else null
	if hit and (not hit.enabled or player.frozen or player.seated):
		hit = null
	if hit != current:
		current = hit
		focus_changed.emit(current)


func _unhandled_input(event: InputEvent) -> void:
	if player.controls_enabled and not player.frozen and current and event.is_action_pressed("interact"):
		current.interact(player)
		focus_changed.emit(current)   # the prompt may have changed (open/close)
