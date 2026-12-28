extends "res://scenes/objects/space_objects/PlasmaStorm.gd"

## 플라즈마 허리케인(T141b, 플라즈마 폭풍의 강화판): 위험 반경 = radius × BodyClass.HURR_SCALE(닿으면 STORM, 판정 = 폭풍 hitbox 식),
## 바깥 회전 고리 = 중심 거리 < radius × HURR_RING이면 자기장처럼 속도를 spin × HURR_MULT × MAG_TURN × DT 돌린다(속력 그대로,
## StageBase._apply_abilities, 자리 = 이 프레임 sim_tick). 능력 무효 아이템이면 원본 폭풍(위험 반경 radius, 고리 없음).
## T151b: 강화 설치탄(부모 Turret DEPLOY + strong)의 Payload면 설치된 동안만 고리도 켜진다. 원본 설치탄 아래면 고리 없음(옛 그대로).
## radius는 원본 폭풍과 같은 뜻(원본이면 이 크기) — 스테이지는 원본 폭풍과 같은 숫자를 쓴다. 시뮬 sim37 storm strong.

const GROUP := "hurricane"
## 짙은 자홍·보라(2026-12-20 사람: 원본 분홍 폭풍과 한눈에 구분). 무효면 원본 분홍 점선.
const C_HURR := Color(0.78, 0.1, 1.0)
const C_RING_HOT := Color(1.0, 0.55, 0.95)
const C_RING_HOT_C := Color(1.0, 0.89, 0.75)  # T161h 초강화 테마 화살촉: 연주황
const ARMS := 8

## 고리 방향: −1 = 반시계(소용돌이 그림과 같은 방향, 기본), +1 = 시계.
@export var spin := -1

## T161h: 150 장식 = 초강화 테마 칠만(검은 몸 + 주황 ACC, 몸 SVG plasma_hurricane_collapse — 프리팹 PlasmaHurricane_Collapse).
## 동작·수치는 강화판 그대로. 무효면 원본 분홍 점선(강화판과 같음).
@export var hyper := false:
	set(value):
		hyper = value
		queue_redraw()

var ability_on := true:
	set(value):
		ability_on = value
		_fit()
		queue_redraw()

## ItemMark·HUD 클릭 크기.
var body_radius := 52.0
var _f := 0


func _ready() -> void:
	super._ready()
	_fit()
	if Engine.is_editor_hint():
		return
	if _ring_allowed():
		add_to_group(GROUP)
	if _dep == null:
		add_to_group("item_target")


func _ring_allowed() -> bool:
	return _dep == null or _dep.strong


func is_ability_object() -> bool:
	return _dep == null


## 지금 위험 반경(그림 반경): 허리케인 radius × HURR_SCALE, 무효면 radius.
func hazard_radius() -> float:
	return radius * (BodyClass.HURR_SCALE if ability_on else 1.0)


func ring_radius() -> float:
	return radius * BodyClass.HURR_RING


## 판정 원·그림 크기를 지금 위험 반경에 맞춘다.
func _fit() -> void:
	if not is_inside_tree():
		return
	var hr := hazard_radius()
	body_radius = hr
	var col := get_node_or_null("Hazard/CollisionShape2D") as CollisionShape2D
	if col and col.shape is CircleShape2D:
		(col.shape as CircleShape2D).radius = BodyClass.hitbox(hr)
	var sp := get_node_or_null("Hazard/Sprite") as Sprite2D
	if sp:
		sp.scale = Vector2.ONE * hr / SVG_RADIUS


## 우주선 중심이 바깥 회전 고리 안인가(능력 무효면 늘 false).
func in_ring(pos: Vector2) -> bool:
	if not ability_on or not _ring_allowed() or (_dep != null and not _dep.deploy_on(_f)):
		return false
	return pos.distance_to(global_position) < ring_radius()


## 고리 회전(MAG_TURN 배수, 부호 = 방향).
func ring_turn() -> float:
	return float(signi(spin) if spin != 0 else -1) * BodyClass.HURR_MULT


func sim_tick(t: float) -> void:
	super.sim_tick(t)
	_f = roundi(t * 60.0)
	var sp := get_node_or_null("Hazard/Sprite") as Sprite2D
	if sp:
		var s := float(signi(spin) if spin != 0 else -1)
		sp.rotation = s * t * (2.4 if not ability_on else 3.2)


## 위험 경고 링(원본 점선 그대로, 반경 = 위험 반경) + 바깥 회전 고리: 옅은 원판 + 경계 링 + spin 방향으로 도는 나선 호(화살촉).
func _draw() -> void:
	var hr := hazard_radius()
	var n := 16
	var ch: Color = BodyClass.COLLAPSE_ACC if hyper else C_HURR  # T161h 초강화 테마: 주황
	var chot: Color = C_RING_HOT_C if hyper else C_RING_HOT
	var dash := PackedVector2Array()  # 점선 고리를 한 번에(렉 2026-12-28), 조각마다 현 2개
	var da := TAU / n * 0.275
	for i in n:
		var a := i * TAU / n + _t * 0.6
		var m := Vector2.from_angle(a + da) * hr * 1.05
		dash.append_array([Vector2.from_angle(a) * hr * 1.05, m, m, Vector2.from_angle(a + da * 2.0) * hr * 1.05])
	draw_multiline(dash, Color(ch if ability_on else C_RING, 0.55 + 0.15 * sin(_t * 3.0)), 2.0 if ability_on else 1.5, true)
	if not ability_on or not _ring_allowed():
		return
	var rr := ring_radius()
	var s := float(signi(spin) if spin != 0 else -1)
	draw_arc(Vector2.ZERO, (rr + hr * 1.05) * 0.5, 0.0, TAU, 56, Color(ch, 0.07 if hyper else 0.11), rr - hr * 1.05, true)
	draw_arc(Vector2.ZERO, rr, 0.0, TAU, 56, Color(ch, 0.75), 2.5, true)
	draw_arc(Vector2.ZERO, rr + 4.0, 0.0, TAU, 56, Color(ch, 0.12), 6.0, true)
	var mid := (rr + hr * 1.05) * 0.5
	for i in ARMS:
		var a0 := i * TAU / ARMS + s * _t * 1.4
		var span := TAU / ARMS * 0.55
		# 호가 도는 방향 쪽 끝에 화살촉(진행 방향 = 우주선이 꺾이는 방향).
		var a1 := a0 + s * span
		draw_arc(Vector2.ZERO, mid, minf(a0, a1), maxf(a0, a1), 10, Color(ch, 0.7), 3.0, true)
		var p := Vector2.RIGHT.rotated(a1) * mid
		var tdir := Vector2.DOWN.rotated(a1) * s
		var nrm := p.normalized()
		var tip := p + tdir * 5.0
		draw_polyline(PackedVector2Array([tip - tdir * 8.0 + nrm * 5.0, tip, tip - tdir * 8.0 - nrm * 5.0]),
			Color(chot, 0.85), 2.0, true)
