extends Node2D

## 소행성/잔해(sim_mover): `use_orbit`이면 행성 궤도, 아니면 `drift_velocity`로 표류.

@export var orbit_target: NodePath
@export var use_orbit := false
@export var orbit_radius := 180.0
@export var orbit_speed := 0.7
@export var phase_rad := 0.0
@export var drift_velocity := Vector2(30.0, 12.0)
## 켜면 준비 단계(출발 전)에는 시작 자리에 멈춰 있고, 출발 순간부터 움직인다(T13b, Stage3).
@export var freeze_until_launch := false

var _base_pos := Vector2.ZERO


func _ready() -> void:
	_base_pos = global_position
	add_to_group("sim_mover")
	sim_tick(0.0)


func sim_tick(t: float) -> void:
	if freeze_until_launch:
		var stage := get_tree().get_first_node_in_group("stage") if is_inside_tree() else null
		if stage == null or not stage.get("launched"):
			t = 0.0
		else:
			t -= float(stage.get("launch_sim_time"))
	if use_orbit:
		var center_node := get_node_or_null(orbit_target) as Node2D
		if center_node == null:
			return
		var angle := phase_rad + orbit_speed * t
		global_position = center_node.global_position + Vector2(cos(angle), sin(angle)) * orbit_radius
	else:
		global_position = _base_pos + drift_velocity * t
