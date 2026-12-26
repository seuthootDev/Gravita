extends Node2D

## 강한 역제곱 중력(gravity_source). 충돌 사망은 자식 `KillZone`(Area2D + ObstacleHazard)에서 처리.
## 값은 `BodyClass.BLACK_HOLE` 한 종류뿐이다(T15b: 어떤 행성보다 훨씬 세다).

var gravity_strength: float = BodyClass.BLACK_HOLE["strength"]
var gravity_radius: float = BodyClass.BLACK_HOLE["radius"]
var gravity_min_dist: float = BodyClass.BLACK_HOLE["min_dist"]


func _ready() -> void:
	add_to_group(Gravity.GROUP)
	# 코어 그림 반경(body) × HITBOX_SCALE. 인스턴스마다 새 Shape(공유 sub_resource를 바꾸지 않는다).
	var col := get_node_or_null("KillZone/CollisionShape2D") as CollisionShape2D
	if col:
		var circle := CircleShape2D.new()
		circle.radius = BodyClass.hitbox(BodyClass.BLACK_HOLE["body"])
		col.shape = circle
	BodyClass.apply_viz(get_node_or_null("GravityViz"), BodyClass.BLACK_HOLE)
	# 그림 전용: 강착 원반 위로 빛 줄기가 돈다(사람 2026-12-08 "자전하면 역동적"). 물리 무관.
	var sp := get_node_or_null("Sprite2D") as Sprite2D
	if sp:
		var mat := ShaderMaterial.new()
		mat.shader = SWIRL
		sp.material = mat


## T161a 붕괴 블랙홀이 삼키는 기준(코어 그림 반경).
func collapse_body() -> float:
	return BodyClass.BLACK_HOLE["body"]


const SWIRL := preload("res://scenes/objects/space_objects/blackhole_swirl.gdshader")


func get_gravity_accel(world_pos: Vector2) -> Vector2:
	return Gravity.accel(global_position, world_pos, gravity_strength, gravity_radius, gravity_min_dist)
