class_name HeadLook
extends SkeletonModifier3D
## Turns the neck and head towards a point, on top of whatever animation is playing.

@export var max_yaw := 65.0
@export var max_pitch := 28.0
var target := Vector3.ZERO
var weight := 0.0                  ## 0 = follow the animation, 1 = look at the target
var _yaw := 0.0
var _pitch := 0.0
var _amount := 0.0


func _process_modification_with_delta(delta: float) -> void:
	var skeleton := get_skeleton()
	var head := skeleton.find_bone("head")
	if head < 0:
		return
	_amount = move_toward(_amount, weight, delta * 2.5)
	var to := skeleton.global_transform.affine_inverse() * target - skeleton.get_bone_global_pose(head).origin
	var yaw := atan2(to.x, to.z)
	if absf(yaw) > deg_to_rad(max_yaw + 35.0):
		yaw = 0.0                  # behind the back: give up instead of twisting
	var blend := 1.0 - exp(-7.0 * delta)
	_yaw = lerp_angle(_yaw, clampf(yaw, -deg_to_rad(max_yaw), deg_to_rad(max_yaw)), blend)
	_pitch = lerpf(_pitch, clampf(-atan2(to.y, Vector2(to.x, to.z).length()), -deg_to_rad(max_pitch), deg_to_rad(max_pitch)), blend)
	if _amount < 0.01:
		return
	for part in [["neck_01", 0.35], ["head", 0.65]]:
		var bone := skeleton.find_bone(part[0])
		var pose := skeleton.get_bone_global_pose(bone)
		var turn := Basis(Vector3.UP, _yaw * part[1] * _amount) * Basis(Vector3.RIGHT, _pitch * part[1] * _amount)
		pose.basis = turn * pose.basis
		skeleton.set_bone_global_pose(bone, pose)
