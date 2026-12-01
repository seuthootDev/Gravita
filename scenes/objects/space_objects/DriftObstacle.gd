extends Node2D

## 소행성/잔해(sim_mover): `use_orbit`이면 행성 궤도, 아니면 `drift_velocity`로 표류.

@export var orbit_target: NodePath
@export var use_orbit := false
@export var orbit_radius := 180.0
@export var orbit_speed := 0.7
@export var phase_rad := 0.0
@export var drift_velocity := Vector2(30.0, 12.0)

var _base_pos := Vector2.ZERO


func _ready() -> void:
	_base_pos = global_position
	add_to_group("sim_mover")
	sim_tick(0.0)


func sim_tick(t: float) -> void:
	if use_orbit:
		var center_node := get_node_or_null(orbit_target) as Node2D
		if center_node == null:
			return
		var angle := phase_rad + orbit_speed * t
		global_position = center_node.global_position + Vector2(cos(angle), sin(angle)) * orbit_radius
	else:
		global_position = _base_pos + drift_velocity * t
