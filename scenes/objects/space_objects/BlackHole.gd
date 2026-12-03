extends Node2D

## 강한 역제곱 중력(gravity_source). 충돌 사망은 자식 `KillZone`(Area2D + ObstacleHazard)에서 처리.

@export var gravity_strength := 10_800_000.0
@export var gravity_radius := 200.0
@export var gravity_min_dist := 40.0

@onready var _gravity_viz: Node2D = $GravityViz


func _ready() -> void:
	add_to_group(Gravity.GROUP)
	if is_instance_valid(_gravity_viz):
		_gravity_viz.set("radius", gravity_radius)
		_gravity_viz.queue_redraw()


func get_gravity_accel(world_pos: Vector2) -> Vector2:
	return Gravity.accel(global_position, world_pos, gravity_strength, gravity_radius, gravity_min_dist)
