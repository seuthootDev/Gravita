extends "res://scenes/objects/space_objects/DriftObstacle.gd"

## 플라즈마 폭풍(T58, 단원 6): 닿으면 실패(STORM)하는 원형 소용돌이. 중력 없음, 아이템 대상 아님(보호막만 막는다).
## 배치(사람 결정 2026-12-08): 행성 공전 = use_orbit(소행성과 같은 식) / 고정 = drift_velocity 0. 왕복은 쓰지 않는다.
## 충돌 = 그림 반경 × HITBOX_SCALE(자식 Hazard 원, 코드가 넣음). 소용돌이 회전은 sim_tick(t)으로만(시뮬 sim14 `storm`).

## plasma_storm.svg 위험 원 반경(viewBox 128, 중심 64).
## T118b: 기믹 설치탄 포대(Turret kind DEPLOY)의 자식 "Payload"면 부모 deploy_on(frame)이 참인 동안만 판정·그림이 켜지고, 아이템 대상이 아니다.
## (설치된 폭풍은 sim_tick에서 Hazard 모양을 켜고 끈다 — Area 판정 그대로, 시뮬 sim31은 프레임 시작 값.)

const SVG_RADIUS := 48.0
const C_RING := Color(1.0, 0.44, 0.85)

## 그림 반경(px). 시작안 30~45.
@export var radius := 40.0

var _t := 0.0
## 설치탄 포대(부모, T118b). null이면 늘 있는 평소 폭풍.
var _dep: Node = null


func _ready() -> void:
	var par := get_parent()
	if par != null and par.has_method("is_deployer") and par.is_deployer():
		_dep = par
	super._ready()
	var col := get_node_or_null("Hazard/CollisionShape2D") as CollisionShape2D
	if col:
		var circle := CircleShape2D.new()
		circle.radius = BodyClass.hitbox(radius)
		col.shape = circle
	var sp := get_node_or_null("Hazard/Sprite") as Sprite2D
	if sp:
		sp.scale = Vector2.ONE * radius / SVG_RADIUS


func deploy_kind() -> String:
	return "storm"


func sim_tick(t: float) -> void:
	super.sim_tick(t)
	_t = t
	if _dep != null and _dep.is_inside_tree():
		var on: bool = _dep.deploy_on(roundi(t * 60.0))
		visible = on
		var col := get_node_or_null("Hazard/CollisionShape2D") as CollisionShape2D
		if col and col.disabled == on:
			col.disabled = not on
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
