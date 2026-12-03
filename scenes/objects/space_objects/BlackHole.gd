extends Node2D

## 강한 역제곱 중력(gravity_source). 충돌 사망은 자식 `KillZone`(Area2D + ObstacleHazard)에서 처리.
## 값은 `BodyClass.BLACK_HOLE` 한 종류뿐이다(T15b: 어떤 행성보다 훨씬 세다).

var gravity_strength: float = BodyClass.BLACK_HOLE["strength"]
var gravity_radius: float = BodyClass.BLACK_HOLE["radius"]
var gravity_min_dist: float = BodyClass.BLACK_HOLE["min_dist"]


func _ready() -> void:
	add_to_group(Gravity.GROUP)
	BodyClass.apply_viz(get_node_or_null("GravityViz"), BodyClass.BLACK_HOLE)


func get_gravity_accel(world_pos: Vector2) -> Vector2:
	return Gravity.accel(global_position, world_pos, gravity_strength, gravity_radius, gravity_min_dist)
