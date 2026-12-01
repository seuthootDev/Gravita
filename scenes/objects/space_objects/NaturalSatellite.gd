extends Node2D

## 천연 위성: 행성 주위 궤도(sim_mover) + 행성보다 약하고 좁은 자체 중력(gravity_source).

@export var orbit_target: NodePath
@export var orbit_radius := 165.0
@export var orbit_speed := 0.55
@export var phase_rad := 0.0

@export var gravity_strength := 1_200_000.0
@export var gravity_radius := 118.0
@export var gravity_min_dist := 40.0

@onready var _gravity_viz: Node2D = $GravityViz


func _ready() -> void:
	add_to_group(Gravity.GROUP)
	add_to_group("sim_mover")
	if is_instance_valid(_gravity_viz):
		_gravity_viz.set("radius", gravity_radius)
		_gravity_viz.queue_redraw()
	sim_tick(0.0)


func sim_tick(t: float) -> void:
	var center_node := get_node_or_null(orbit_target) as Node2D
	if center_node == null:
		return
	var angle := phase_rad + orbit_speed * t
	global_position = center_node.global_position + Vector2(cos(angle), sin(angle)) * orbit_radius


func get_gravity_accel(world_pos: Vector2) -> Vector2:
	return Gravity.accel(global_position, world_pos, gravity_strength, gravity_radius, gravity_min_dist)
