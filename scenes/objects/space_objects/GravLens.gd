@tool
extends Node2D

## 중력 렌즈(T97, 단원 11). 중력·충돌·판정 없음 — "보기만 바꾸는" 기믹.
## 우주선 중심이 렌즈(볼록 타원) 안이면 우주선 그림(선체·불꽃 등)만 고정 벡터 shift만큼 옮겨 그린다.
## 경계 안쪽 EDGE px 띠에서 0 → 1로 보간(그림만, 결정적). 물리·Goal·별·충돌은 실제 자리(StageBase._update_lens).
## 그림 = 유리 볼록 렌즈(안쪽 배경을 휘는 셰이더 + 가장자리 유리 띠 + 하이라이트). 어긋남 화살표는 없다(사람 결정 2026-12-10).
## preview = 준비 단계에만 예시 점선(곧은 실제 길 흰 점선 → 보이는 길 금색 점선, 입문 스테이지용).
## 노드는 돌려도 되지만 키우지 않는다(scale 1). shift는 월드 벡터라 노드 회전과 무관하다.

const GROUP := "grav_lens"
## 경계 안쪽 보간 띠 폭(px).
const EDGE := 20.0
const SEG := 72
const C_RING := Color(0.86, 0.93, 1.0)
const C_SEEN := Color(1.0, 0.84, 0.45) # 예시 점선(보이는 길)
const C_GLASS := Color(0.62, 0.86, 1.0)
const GLASS_SHADER := preload("res://scenes/objects/space_objects/GravLensGlass.gdshader")
const C_REAL := Color(1, 1, 1)

## 타원 반축(px). 시작안 110~150.
@export var radii := Vector2(130, 90):
	set(value):
		radii = value
		if _glass != null:
			_make_glass()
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
var _glass: Polygon2D


func _ready() -> void:
	_make_glass()
	if Engine.is_editor_hint():
		return
	add_to_group(GROUP)
	add_to_group("sim_mover")


func _process(_delta: float) -> void:
	if _glass != null:
		_glass.material.set_shader_parameter("px_scale", get_global_transform_with_canvas().get_scale().x * get_viewport().get_stretch_transform().get_scale().x)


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
	# 유리 볼록 렌즈(사람 피드백 2026-12-10): 확대 굴절(_glass 셰이더, 부모 그림 뒤) + 가장자리 유리 띠 + 하이라이트.
	_draw_glass(C_RING, C_GLASS)
	var s := shift.rotated(-global_rotation)
	if preview and _prep:
		_draw_preview(s, _side_dir(s))


## 유리 그림(테두리 색 ring_col, 유리 색 glass_col). 아인슈타인 링이 보라빛 색으로 다시 쓴다.
func _draw_glass(ring_col: Color, glass_col: Color) -> void:
	var ring := _ellipse(1.0)
	draw_colored_polygon(ring, Color(glass_col, 0.035))
	# 가장자리 유리 두께 띠: 안쪽으로 옅어지는 겹 타원.
	for i in 6:
		var k := 1.0 - i * 0.035
		draw_polyline(_ellipse(k), Color(glass_col, 0.16 * (1.0 - i / 6.0)), 3.0, true)
	# 테두리: 바깥 글로우 + 얇은 밝은 선.
	draw_polyline(ring, Color(glass_col, 0.08), 8.0, true)
	draw_polyline(ring, Color(ring_col, 0.85), 1.5, true)
	# 하이라이트: 왼쪽 위 반사 두 줄 + 작은 점, 오른쪽 아래 옅은 반사.
	_arc(0.84, 3.55, 4.45, 5.0, Color(1, 1, 1, 0.42))
	_arc(0.72, 3.75, 4.25, 2.5, Color(1, 1, 1, 0.22))
	var spot := Vector2(cos(4.0) * radii.x, sin(4.0) * radii.y) * 0.55
	draw_circle(spot, 3.0, Color(1, 1, 1, 0.35))
	_arc(0.86, 0.35, 1.25, 2.5, Color(ring_col, 0.18))


## 타원 위 호(각 a0~a1, 반축 배율 k).
func _arc(k: float, a0: float, a1: float, w: float, c: Color) -> void:
	var pts := PackedVector2Array()
	var n := 18
	for i in n + 1:
		var a := lerpf(a0, a1, float(i) / n)
		pts.append(Vector2(cos(a) * radii.x, sin(a) * radii.y) * k)
	draw_polyline(pts, c, w, true)


## 휨: 렌즈 뒤 배경(별)을 점 렌즈처럼 휘게 보이는 셰이더 다각형(그림만, 우주선·천체는 위에 그려져 안 휜다).
func _make_glass() -> void:
	if _glass != null:
		_glass.polygon = _ellipse(1.0)
		_glass.material.set_shader_parameter("radii", radii)
		return
	_glass = Polygon2D.new()
	_glass.show_behind_parent = true
	var mat := ShaderMaterial.new()
	mat.shader = GLASS_SHADER
	_glass.material = mat
	add_child(_glass)
	_make_glass()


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
	_dashed(seen, Color(C_SEEN, 0.85), real)


## 점선. skip과 같은 구간(어긋나지 않은 곳)은 건너뛴다 — 보이는 길은 렌즈 안에서만 그린다(자기 자신을 넘기면 다 그림).
func _dashed(pts: PackedVector2Array, c: Color, skip: PackedVector2Array) -> void:
	var own := pts == skip
	for i in range(0, pts.size() - 1, 2):
		if not own and pts[i] == skip[i] and pts[i + 1] == skip[i + 1]:
			continue
		draw_line(pts[i], pts[i + 1], c, 2.0, true)
