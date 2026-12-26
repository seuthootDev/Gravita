@tool
extends Area2D

## 행성: gravity_source(중력) + sim_mover(흔들림) + 몸체 충돌 시 PLANET_COLLISION.
## 물리는 그림이 아니라 크기 등급(`size_class`)으로 정한다. 값은 `BodyClass.PLANET` 표에만 있다(T15b).

## 행성 SVG 6종은 모두 몸체 원 반경을 112로 그린다(docs/ASSETS.md). 스프라이트 scale = body_radius / 112.
const SVG_BODY_RADIUS := 112.0

@export var size_class: BodyClass.Size = BodyClass.Size.MEDIUM:
	set(value):
		size_class = value
		if is_node_ready():
			_apply_class()
## 상하 흔들림(px, rad/s). 스테이지 sim_time으로 움직인다. 0이면 고정.
@export var bob_amp := 0.0
@export var bob_speed := 0.45

var gravity_strength := 0.0
var gravity_min_dist := 60.0
var gravity_radius := 240.0
var body_radius := 50.0

var _base_pos := Vector2.ZERO


func _ready() -> void:
	_apply_class()
	if Engine.is_editor_hint():
		return
	_base_pos = position
	add_to_group(Gravity.GROUP)
	add_to_group("sim_mover")
	body_entered.connect(_on_body_entered)
	# 그림 전용 자전·둥실(물리 무관). 위치로 시드를 정해 같은 스테이지는 늘 같은 모습.
	PlanetLife.apply(get_node_or_null("Sprite") as Sprite2D, absf(sin(global_position.x * 0.013 + global_position.y * 0.029)) * 0.999)


## T161a 붕괴 블랙홀이 삼키는 기준(중심 거리 − 이 값 ≤ 지평선).
func collapse_body() -> float:
	return body_radius


func _apply_class() -> void:
	var spec := BodyClass.planet(size_class)
	gravity_strength = spec["strength"]
	gravity_min_dist = spec["min_dist"]
	gravity_radius = spec["radius"]
	body_radius = spec["body"]
	var sprite := get_node_or_null("Sprite") as Sprite2D
	if sprite:
		var s := body_radius / SVG_BODY_RADIUS
		sprite.scale = Vector2(s, s)
	if not Engine.is_editor_hint():
		# 인스턴스마다 새 Shape를 만든다. 공유 sub_resource를 바꾸면 같은 프리팹의 다른 행성도 바뀐다.
		_set_circle("BodyCollision", BodyClass.hitbox(body_radius))
		_set_circle("GravityField/GravityShape", gravity_radius)
	BodyClass.apply_viz(get_node_or_null("GravityViz"), spec)


func _set_circle(path: String, r: float) -> void:
	var col := get_node_or_null(path) as CollisionShape2D
	if col:
		var circle := CircleShape2D.new()
		circle.radius = r
		col.shape = circle


func sim_tick(t: float) -> void:
	if bob_amp != 0.0:
		position = _base_pos + Vector2(0.0, bob_amp * sin(t * bob_speed))


func get_gravity_accel(world_pos: Vector2) -> Vector2:
	return Gravity.accel(global_position, world_pos, gravity_strength, gravity_radius, gravity_min_dist)


func get_gravity_radius() -> float:
	return gravity_radius


func _on_body_entered(body: Node) -> void:
	if not body.is_in_group("player"):
		return
	var stage := get_tree().get_first_node_in_group("stage")
	if stage:
		stage.game_over("PLANET_COLLISION")
