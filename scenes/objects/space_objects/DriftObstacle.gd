extends Node2D

## 소행성/잔해(sim_mover): `use_orbit`이면 행성 궤도, 아니면 `drift_velocity`로 표류.

@export var orbit_target: NodePath
@export var use_orbit := false
@export var orbit_radius := 180.0
@export var orbit_speed := 0.35
@export var phase_rad := 0.0
@export var drift_velocity := Vector2(15.0, 6.0)
## 표류를 되풀이하는 주기(초). 0이면 끝없이 직선으로 간다. 0보다 크면 시작점(씬 위치)에서
## drift_velocity * drift_period만큼 간 뒤 시작점으로 돌아온다. 양 끝을 화면 밖에 두면 순간이동이 안 보인다(T13d).
@export var drift_period := 0.0
## sim_time 0일 때 이미 지난 표류 시간(초). 주기 안의 시작 위상.
@export var drift_phase := 0.0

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
		var dt := t + drift_phase
		if drift_period > 0.0:
			dt = fposmod(dt, drift_period)
		global_position = _base_pos + drift_velocity * dt
