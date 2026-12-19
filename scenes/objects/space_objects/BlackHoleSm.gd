extends "res://scenes/objects/space_objects/BlackHole.gd"

## 초대질량 블랙홀(T141a, 블랙홀의 강화판): 수치 = BodyClass.SMBH(코어 같음, 영향권 × 1.3, 세기 2,700만) +
## 강착원반 고리(반경 DISK_RADIUS, 띠 ±DISK_HALF_W, 마주 본 틈 2개 각 DISK_GAP_DEG, DISK_PERIOD 프레임에 한 바퀴 — 화면 시계 방향).
## 고리에 우주선 중심이 닿거나 이 프레임에 건너면(틈 밖) StageBase._apply_hazards가 DISK.
## 능력 무효 아이템이면 블랙홀 수치, 고리 없음(몸체 그림 그대로). 시뮬 sim36 `smbh` 항목과 같은 식.

const GROUP := "smbh"
## 짙은 남보라 원반 + 진홍·자홍 빛(2026-12-19 사람 결정 B2: 테서랙트 주황과 구분, 무섭게).
const C_DISK := Color(0.33, 0.05, 0.62)
const C_DISK_HOT := Color(1.0, 0.18, 0.54)

## 첫 틈 가운데 각(도, 0 = 오른쪽, 화면 시계 방향 +), frame 0 기준.
@export var disk_phase_deg := 0.0

var ability_on := true:
	set(value):
		ability_on = value
		_apply_strength()

var _frame := 0


func _ready() -> void:
	super._ready()
	_apply_strength()
	if Engine.is_editor_hint():
		return
	add_to_group(GROUP)
	add_to_group("sim_mover")


func is_ability_object() -> bool:
	return true


func _apply_strength() -> void:
	var spec: Dictionary = BodyClass.SMBH if ability_on else BodyClass.BLACK_HOLE
	gravity_strength = spec["strength"]
	gravity_radius = spec["radius"]
	gravity_min_dist = spec["min_dist"]
	if is_inside_tree():
		BodyClass.apply_viz(get_node_or_null("GravityViz"), spec)
	queue_redraw()


func sim_tick(t: float) -> void:
	_frame = roundi(t * 60.0)
	queue_redraw()


## frame f의 첫 틈 가운데 각(라디안).
func gap_angle(f: int) -> float:
	return deg_to_rad(disk_phase_deg) + TAU * float(f) / BodyClass.DISK_PERIOD


## 각 a(라디안, 블랙홀 기준)가 틈 안인가.
func in_gap(a: float, f: int) -> bool:
	var x := fposmod(a - gap_angle(f), PI)
	var h := deg_to_rad(BodyClass.DISK_GAP_DEG) * 0.5
	return x < h or x > PI - h


## 우주선 중심이 이 프레임에 고리 띠 안이거나 고리를 건넜고(프레임 시작 자리 prev), 그 자리가 틈 밖인가.
func disk_hits(prev: Vector2, pos: Vector2, f: int) -> bool:
	if not ability_on:
		return false
	var r := BodyClass.DISK_RADIUS
	var s1 := pos.distance_to(global_position) - r
	var hit := absf(s1) <= BodyClass.DISK_HALF_W or (prev.distance_to(global_position) - r) * s1 < 0.0
	if not hit:
		return false
	var rel := pos - global_position
	return not in_gap(atan2(rel.y, rel.x), f)


## 고리: 틈 2개를 뺀 호 두 개(띠 폭 그대로) + 안쪽 밝은 선. 판정과 같은 각.
func _draw() -> void:
	if not ability_on:
		return
	var r := BodyClass.DISK_RADIUS
	var h := deg_to_rad(BodyClass.DISK_GAP_DEG) * 0.5
	var g := gap_angle(_frame)
	for k in 2:
		var a0 := g + k * PI + h
		var a1 := g + (k + 1) * PI - h
		draw_arc(Vector2.ZERO, r, a0, a1, 48, Color(C_DISK_HOT, 0.45), BodyClass.DISK_HALF_W * 2.0 + 10.0, true)
		draw_arc(Vector2.ZERO, r, a0, a1, 48, Color(C_DISK, 0.85), BodyClass.DISK_HALF_W * 2.0, true)
		draw_arc(Vector2.ZERO, r, a0, a1, 48, Color(C_DISK_HOT, 0.9), 2.5, true)
