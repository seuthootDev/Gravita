@tool
extends Area2D

## 행성: gravity_source(중력) + sim_mover(흔들림) + 몸체 충돌 시 PLANET_COLLISION.

## 행성 SVG 6종은 모두 몸체 원 반경을 112로 그린다(docs/ASSETS.md). 스프라이트 scale = body_radius / 112.
const SVG_BODY_RADIUS := 112.0

@export var gravity_strength := 2_160_000.0
@export var gravity_min_dist := 60.0
## `GravityField/GravityShape` 원 반경에 곱합니다 (물리·시각 일치).
@export var gravity_radius_scale := 1.0
## 충돌 반경 = 시각 반경. 스프라이트 크기와 BodyCollision을 함께 맞춘다.
@export var body_radius := 46.0:
	set(value):
		body_radius = maxf(value, 1.0)
		if is_node_ready():
			_apply_body_radius()
## 상하 흔들림(px, rad/s). 스테이지 sim_time으로 움직인다. 0이면 고정.
@export var bob_amp := 0.0
@export var bob_speed := 0.45

var _base_pos := Vector2.ZERO


func _ready() -> void:
	_apply_body_radius()
	if Engine.is_editor_hint():
		return
	_base_pos = position
	add_to_group(Gravity.GROUP)
	add_to_group("sim_mover")
	body_entered.connect(_on_body_entered)
	var viz := get_node_or_null("GravityViz")
	if viz:
		viz.set("radius", get_gravity_radius())
		viz.queue_redraw()


func _apply_body_radius() -> void:
	var sprite := get_node_or_null("Sprite") as Sprite2D
	if sprite:
		var s := body_radius / SVG_BODY_RADIUS
		sprite.scale = Vector2(s, s)
	var col := get_node_or_null("BodyCollision") as CollisionShape2D
	if col and not Engine.is_editor_hint():
		# 인스턴스마다 새 Shape를 만든다. 공유 sub_resource를 바꾸면 같은 프리팹의 다른 행성도 바뀐다.
		var circle := CircleShape2D.new()
		circle.radius = body_radius
		col.shape = circle


func sim_tick(t: float) -> void:
	if bob_amp != 0.0:
		position = _base_pos + Vector2(0.0, bob_amp * sin(t * bob_speed))


func get_gravity_accel(world_pos: Vector2) -> Vector2:
	return Gravity.accel(global_position, world_pos, gravity_strength, get_gravity_radius(), gravity_min_dist)


func get_gravity_radius() -> float:
	var shape := get_node_or_null("GravityField/GravityShape") as CollisionShape2D
	if shape and shape.shape is CircleShape2D:
		return (shape.shape as CircleShape2D).radius * gravity_radius_scale
	return 260.0 * gravity_radius_scale


func _on_body_entered(body: Node) -> void:
	if not body.is_in_group("player"):
		return
	var stage := get_tree().get_first_node_in_group("stage")
	if stage:
		stage.game_over("PLANET_COLLISION")
