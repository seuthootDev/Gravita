extends Node2D

## 중력 없음. `orbit_target`(보통 행성) 주위를 등속 원운동(sim_mover).
## T122: 인공위성 여러 종류(프리팹 `Obstacle_Sat*`)가 같이 쓴다. 충돌은 자식 Hazard의 원이라 돌려도 판정은 그대로다.

@export var orbit_target: NodePath
@export var orbit_radius := 140.0
@export var orbit_speed := 0.45
@export var phase_rad := 0.0
## true면 rotation = 공전 각(행성 → 위성 방향) + face_offset_deg. 그림의 +X가 바깥을 본다.
@export var face_orbit := false
@export var face_offset_deg := 0.0
## 자전(rad/s). face_orbit이 꺼져 있을 때만 쓴다.
@export var spin := 0.0


func _ready() -> void:
	add_to_group("sim_mover")
	sim_tick(0.0)


func sim_tick(t: float) -> void:
	var center_node := get_node_or_null(orbit_target) as Node2D
	if center_node == null:
		return
	var angle := phase_rad + orbit_speed * t
	global_position = center_node.global_position + Vector2(cos(angle), sin(angle)) * orbit_radius
	if face_orbit:
		rotation = angle + deg_to_rad(face_offset_deg)
	elif spin != 0.0:
		rotation = spin * t
