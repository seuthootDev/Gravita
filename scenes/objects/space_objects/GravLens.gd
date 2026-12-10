@tool
extends Node2D

## 중력 렌즈(T97, 단원 11). 중력·충돌·판정 없음 — "보기만 바꾸는" 기믹.
## 우주선 중심이 렌즈(볼록 타원) 안이면 우주선 그림(선체·불꽃 등)만 고정 벡터 shift만큼 옮겨 그린다.
## 경계 안쪽 EDGE px 띠에서 0 → 1로 보간(그림만, 결정적). 물리·Goal·별·충돌은 실제 자리(StageBase._update_lens).
## 그림 = 아인슈타인 고리(밝은 얇은 고리 + 반투명 띠) + 안쪽 일렁임 + 고리 위 화살표(방향·길이 = shift 그대로).
## preview = 준비 단계에만 예시 점선(곧은 실제 길 흰 점선 → 보이는 길 금색 점선, 입문 스테이지용).
## 노드는 돌려도 되지만 키우지 않는다(scale 1). shift는 월드 벡터라 노드 회전과 무관하다.

const GROUP := "grav_lens"
## 경계 안쪽 보간 띠 폭(px).
const EDGE := 20.0
const SEG := 72
const C_RING := Color(0.86, 0.93, 1.0)
const C_ARROW := Color(1.0, 0.84, 0.45)
const C_REAL := Color(1, 1, 1)

## 타원 반축(px). 시작안 110~150.
@export var radii := Vector2(130, 90):
	set(value):
		radii = value
		queue_redraw()
## 어긋남(월드 px). 시작안 길이 50~80.
@export var shift := Vector2(0, -60):
	set(value):
		shift = value
		queue_redraw()
## 준비 단계 예시 점선(입문용).
@export var preview := false:
	set(value):
		preview = value
		queue_redraw()

var _t := 0.0
var _prep := true


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	add_to_group(GROUP)
	add_to_group("sim_mover")


func sim_tick(t: float) -> void:
	_t = t
	var st := get_parent()
	_prep = st == null or st.get("launched") != true
	queue_redraw()


## 0(밖) ~ 1(경계에서 EDGE px 이상 안쪽). 경계까지 거리는 중심에서 나가는 지름 방향 근사 |q|·(1/ρ − 1).
func weight(world_pos: Vector2) -> float:
	return _weight_local(global_transform.affine_inverse() * world_pos)


func _weight_local(q: Vector2) -> float:
	var rho := sqrt(pow(q.x / radii.x, 2) + pow(q.y / radii.y, 2))
	if rho >= 1.0:
		return 0.0
	if rho < 1e-6:
		return 1.0
	return clampf(q.length() * (1.0 / rho - 1.0) / EDGE, 0.0, 1.0)


## 이 자리에 있는 우주선 그림의 어긋남(월드).
func offset_at(world_pos: Vector2) -> Vector2:
	return shift * weight(world_pos)


func _ellipse(k: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in SEG + 1:
		var a := i * TAU / SEG
		pts.append(Vector2(cos(a) * radii.x, sin(a) * radii.y) * k)
	return pts


## 예시 길 방향: shift에 수직, 화면 위쪽(없으면 오른쪽) 쪽.
func _side_dir(s_local: Vector2) -> Vector2:
	if s_local.length_squared() < 1e-6:
		return Vector2.UP
	var d := s_local.orthogonal().normalized()
	if d.y > 0.0 or (is_zero_approx(d.y) and d.x < 0.0):
		d = -d
	return d


func _on_ring(d: Vector2) -> Vector2:
	return d / sqrt(pow(d.x / radii.x, 2) + pow(d.y / radii.y, 2))


func _draw() -> void:
	var ring := _ellipse(1.0)
	draw_colored_polygon(ring, Color(C_RING, 0.045))
	# 일렁임: 안쪽에서 바깥으로 천천히 퍼지는 옅은 타원 셋(sim_time 기준).
	for i in 3:
		var k := fposmod(_t * 0.09 + i / 3.0, 1.0)
		draw_polyline(_ellipse(0.25 + 0.7 * k), Color(C_RING, 0.13 * sin(k * PI)), 1.5, true)
	# 아인슈타인 고리: 반투명 띠를 겹쳐 글로우, 가운데 밝은 얇은 고리.
	draw_polyline(ring, Color(C_RING, 0.07), 12.0, true)
	draw_polyline(ring, Color(C_RING, 0.14), 6.0, true)
	draw_polyline(ring, Color(C_RING, 0.95), 2.0, true)
	var s := shift.rotated(-global_rotation)
	var d := _side_dir(s)
	if preview and _prep:
		_draw_preview(s, d)
	if s.length_squared() < 1.0:
		return
	# 고리 위 화살표: 꼬리(빈 원)를 shift 반대쪽 고리에 두고 안쪽으로. 꼬리 = 실제 자리, 머리 = 보이는 자리, 길이 = |shift|.
	# (예시 점선은 shift에 수직인 지름이라 화살표와 겹치지 않는다. |shift| < 반축이어야 고리 안에 머문다.)
	var u := s.normalized()
	var a := _on_ring(-u)
	var b := a + s
	draw_line(a, b - u * 9.0, Color(C_ARROW, 0.95), 3.0, true)
	draw_colored_polygon(PackedVector2Array([b, b - u * 12.0 + u.orthogonal() * 7.0, b - u * 12.0 - u.orthogonal() * 7.0]), C_ARROW)
	draw_arc(a, 4.5, 0.0, TAU, 20, Color(C_ARROW, 0.95), 2.0, true)


## 예시: 렌즈를 가로지르는 곧은 실제 길(흰 점선)과 그 길을 날 때 보이는 그림의 길(금색 점선).
func _draw_preview(s: Vector2, d: Vector2) -> void:
	var reach := _on_ring(d).length() + 40.0
	var real := PackedVector2Array()
	var seen := PackedVector2Array()
	var n := 60
	for i in n + 1:
		var q := d * lerpf(-reach, reach, float(i) / n)
		real.append(q)
		seen.append(q + s * _weight_local(q))
	_dashed(real, Color(C_REAL, 0.55), real)
	_dashed(seen, Color(C_ARROW, 0.85), real)


## 점선. skip과 같은 구간(어긋나지 않은 곳)은 건너뛴다 — 보이는 길은 렌즈 안에서만 그린다(자기 자신을 넘기면 다 그림).
func _dashed(pts: PackedVector2Array, c: Color, skip: PackedVector2Array) -> void:
	var own := pts == skip
	for i in range(0, pts.size() - 1, 2):
		if not own and pts[i] == skip[i] and pts[i + 1] == skip[i + 1]:
			continue
		draw_line(pts[i], pts[i + 1], c, 2.0, true)
