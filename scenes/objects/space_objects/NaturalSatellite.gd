extends Node2D

## 천연 위성: 행성 주위 궤도(sim_mover) + 행성보다 약하고 좁은 자체 중력(gravity_source).
## 물리는 크기 등급(`size_class`)으로 정한다. 값은 `BodyClass.MOON` 표에만 있다(T15b).

## moon.svg 몸체 반경(px). 스프라이트 scale = body / 56.
const SVG_BODY_RADIUS := 56.0

@export var size_class: BodyClass.Size = BodyClass.Size.MEDIUM
@export var orbit_target: NodePath
@export var orbit_radius := 165.0
@export var orbit_speed := 0.275
@export var phase_rad := 0.0

var gravity_strength := 0.0
var gravity_radius := 110.0
var gravity_min_dist := 40.0
var body_radius := 14.0


func _ready() -> void:
	var spec := BodyClass.moon(size_class)
	gravity_strength = spec["strength"]
	gravity_radius = spec["radius"]
	gravity_min_dist = spec["min_dist"]
	body_radius = spec["body"]
	var sprite := get_node_or_null("Hazard/Sprite2D") as Sprite2D
	if sprite:
		var s := body_radius / SVG_BODY_RADIUS
		sprite.scale = Vector2(s, s)
	var col := get_node_or_null("Hazard/CollisionShape2D") as CollisionShape2D
	if col:
		var circle := CircleShape2D.new()
		circle.radius = BodyClass.hitbox(body_radius)
		col.shape = circle
	BodyClass.apply_viz(get_node_or_null("GravityViz"), spec)
	add_to_group(Gravity.GROUP)
	add_to_group("sim_mover")
	sim_tick(0.0)


func sim_tick(t: float) -> void:
	var center_node := get_node_or_null(orbit_target) as Node2D
	if center_node == null:
		return
	var angle := phase_rad + orbit_speed * t
	global_position = center_node.global_position + Vector2(cos(angle), sin(angle)) * orbit_radius


## T161a 붕괴 블랙홀이 삼키는 기준.
func collapse_body() -> float:
	return body_radius


func get_gravity_accel(world_pos: Vector2) -> Vector2:
	return Gravity.accel(global_position, world_pos, gravity_strength, gravity_radius, gravity_min_dist)
