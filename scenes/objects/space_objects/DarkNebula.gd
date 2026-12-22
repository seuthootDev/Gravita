@tool
extends "res://scenes/objects/space_objects/GasCloud.gd"

## 암흑 성운(T141a, 가스 구름의 강화판): 숨김 반경 = radius × BodyClass.NEBULA_SCALE, 노드 자리 = 시작점(씬 위치) +
## travel × 삼각파(시작점 → 끝점 → 시작점, 속력 NEBULA_SPEED px/s, drift_phase 초 = sim_time 0일 때 이미 간 시간).
## 숨김 규칙은 가스 구름 그대로. 능력 무효 아이템이면 꺼진 원본 구름과 같음 — 반경 radius, 시작점에 멈춤, 숨기지 않음
## (INBOX 2026-12-22 09:20, 12-13 "원본 수준"을 뒤집음).
## 시뮬 sim36 `clouds` 항목 strong=True와 같은 식.

## 시작점에서 끝점까지(px). 0이면 제자리.
@export var travel := Vector2.ZERO
@export var drift_phase := 0.0

const C_RIM := Color(0.62, 0.42, 0.95)
var _base := Vector2.ZERO
var _based := false


func _ready() -> void:
	super._ready()
	if Engine.is_editor_hint():
		return
	_base = global_position
	_based = true
	sim_tick(0.0)


func eff_radius() -> float:
	return radius * (BodyClass.NEBULA_SCALE if ability_on else 1.0)


func _fit() -> void:
	body_radius = eff_radius()
	var s := get_node_or_null("Sprite") as Sprite2D
	if s:
		s.scale = Vector2.ONE * (eff_radius() / SVG_RADIUS)
		s.modulate.a = 1.0 if ability_on else 0.35


## 우주선 중심이 성운 안인가. 능력 무효면 늘 false(꺼진 구름).
func hides(world_pos: Vector2) -> bool:
	return ability_on and world_pos.distance_to(global_position) < eff_radius()


## t초에 시작점에서 간 비율(0~1, 삼각파).
func travel_k(t: float) -> float:
	var L := travel.length()
	if L <= 1e-6 or not ability_on:
		return 0.0
	var s := fposmod((t + drift_phase) * BodyClass.NEBULA_SPEED, 2.0 * L)
	return (s if s <= L else 2.0 * L - s) / L


func sim_tick(t: float) -> void:
	if _based:
		global_position = _base + travel * travel_k(t)
	super.sim_tick(t)


## 가장자리만 옅게 빛나는 테 + 천천히 도는 어두운 덩이(판정과 무관).
func _draw() -> void:
	if not ability_on:
		return
	var r := eff_radius()
	for i in 10:
		var a := i * TAU / 10 + _t * 0.08
		var c := Vector2.RIGHT.rotated(a) * r * 0.55
		draw_circle(c, r * 0.3, Color(0.05, 0.02, 0.1, 0.18))
	draw_arc(Vector2.ZERO, r - 3.0, 0.0, TAU, 96, Color(C_RIM, 0.22), 8.0, true)
	draw_arc(Vector2.ZERO, r - 1.5, 0.0, TAU, 96, Color(C_RIM, 0.5), 2.0, true)
