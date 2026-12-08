extends "res://scenes/objects/space_objects/DriftObstacle.gd"

## 플라즈마 폭풍(T58, 단원 6): 닿으면 실패(STORM)하는 원형 소용돌이. 중력 없음, 아이템 대상 아님(보호막만 막는다).
## 배치(사람 결정 2026-12-08): 행성 공전 = use_orbit(소행성과 같은 식) / 고정 = drift_velocity 0. 왕복은 쓰지 않는다.
## 충돌 = 그림 반경 × HITBOX_SCALE(자식 Hazard 원, 코드가 넣음). 소용돌이 회전은 sim_tick(t)으로만(시뮬 sim14 `storm`).

## plasma_storm.svg 위험 원 반경(viewBox 128, 중심 64).
const SVG_RADIUS := 48.0
const C_RING := Color(1.0, 0.44, 0.85)

## 그림 반경(px). 시작안 30~45.
@export var radius := 40.0

var _t := 0.0


func _ready() -> void:
	super._ready()
	var col := get_node_or_null("Hazard/CollisionShape2D") as CollisionShape2D
	if col:
		var circle := CircleShape2D.new()
		circle.radius = BodyClass.hitbox(radius)
		col.shape = circle
	var sp := get_node_or_null("Hazard/Sprite") as Sprite2D
	if sp:
		sp.scale = Vector2.ONE * radius / SVG_RADIUS


func sim_tick(t: float) -> void:
	super.sim_tick(t)
	_t = t
	var sp := get_node_or_null("Hazard/Sprite") as Sprite2D
	if sp:
		sp.rotation = -t * 2.4
	queue_redraw()


## 바깥 경고: 맥동하는 분홍 점선 링(판정 반경 근처) — 소행성 hazard_ring과 같은 역할.
func _draw() -> void:
	var r := radius * 1.05
	var n := 16
	for i in n:
		var a := i * TAU / n + _t * 0.6
		draw_arc(Vector2.ZERO, r, a, a + TAU / n * 0.55, 6, Color(C_RING, 0.45 + 0.15 * sin(_t * 3.0)), 1.5, true)
