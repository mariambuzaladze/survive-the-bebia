class_name Daylight
extends Node
## Moves the sun and colours the sky according to Game.minutes. Noon looks exactly as designed;
## everything after that is a blend between the rows of KEYS.

@export var sun: DirectionalLight3D
@export var world: WorldEnvironment
@export var evening_lights: Node3D      ## switched on at dusk

# hour: sun direction, sun colour, sun energy, sky tint, sky glow, ambient energy, fog colour, stars, exposure
const KEYS := {
	12.0: [Vector3(-0.376, 0.741, 0.557), Color(1, 0.93, 0.8), 1.35, Color(1, 1, 1), 0.0, 1.0, Color(0.66, 0.75, 0.84), 0.0],
	15.5: [Vector3(-0.60, 0.62, 0.50), Color(1, 0.91, 0.76), 1.35, Color(1, 0.99, 0.96), 0.0, 1.0, Color(0.68, 0.75, 0.82), 0.0],
	18.0: [Vector3(-0.80, 0.36, 0.46), Color(1, 0.82, 0.58), 1.35, Color(1, 0.94, 0.86), 0.12, 0.92, Color(0.76, 0.73, 0.70), 0.0],
	19.75: [Vector3(-0.90, 0.17, 0.40), Color(1, 0.62, 0.34), 1.15, Color(0.86, 0.72, 0.70), 0.5, 0.72, Color(0.72, 0.56, 0.50), 0.0],
	20.75: [Vector3(-0.92, 0.10, 0.36), Color(0.95, 0.48, 0.34), 0.35, Color(0.40, 0.38, 0.52), 0.42, 0.55, Color(0.36, 0.32, 0.40), 0.25],
	21.75: [Vector3(-0.50, 0.55, 0.60), Color(0.50, 0.62, 0.95), 0.16, Color(0.13, 0.16, 0.28), 0.08, 0.42, Color(0.10, 0.13, 0.20), 1.0],
}
var _shown := -1.0
var _windows: StandardMaterial3D


func _ready() -> void:
	_windows = load("res://assets/materials/glass_curtain.tres")
	_windows.emission_enabled = true
	_windows.emission = Color(1.0, 0.68, 0.32)
	_windows.emission_energy_multiplier = 0.0
	_apply(Game.minutes / 60.0)


func _process(_delta: float) -> void:
	# the sky light is recalculated on every change, so move in small steps instead of every frame
	if absf(Game.minutes - _shown) >= 1.5:
		_apply(Game.minutes / 60.0)


func _apply(hour: float) -> void:
	_shown = hour * 60.0
	var hours := KEYS.keys()
	var a: float = hours[0]
	var b: float = hours[-1]
	for h: float in hours:
		if h <= hour:
			a = h
	for i in range(hours.size() - 1, -1, -1):
		if hours[i] >= hour:
			b = hours[i]
	var t := 0.0 if is_equal_approx(a, b) else clampf((hour - a) / (b - a), 0.0, 1.0)
	var x: Array = KEYS[a]
	var y: Array = KEYS[b]
	sun.look_at_from_position((x[0] as Vector3).lerp(y[0], t).normalized() * 50.0, Vector3.ZERO)
	sun.light_color = (x[1] as Color).lerp(y[1], t)
	sun.light_energy = lerpf(x[2], y[2], t)
	var env := world.environment
	var sky := env.sky.sky_material as ShaderMaterial
	sky.set_shader_parameter("tint", (x[3] as Color).lerp(y[3], t))
	sky.set_shader_parameter("glow_amount", lerpf(x[4], y[4], t))
	sky.set_shader_parameter("stars", lerpf(x[7], y[7], t))
	env.ambient_light_energy = lerpf(x[5], y[5], t)
	env.fog_light_color = (x[6] as Color).lerp(y[6], t)
	var dusk := smoothstep(19.5, 20.6, hour)
	evening_lights.visible = dusk > 0.0
	for light: OmniLight3D in evening_lights.find_children("*", "OmniLight3D", true, false):
		light.light_energy = float(light.get_meta("energy", 1.0)) * dusk
	_windows.emission_energy_multiplier = 1.6 * dusk
