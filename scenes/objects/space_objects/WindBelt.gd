@tool
extends Node2D

## 직선 바람 띠(T74, 단원 8 "STEVE"). 중력·충돌 없음. 우주선 중심이 띠(로컬 사각형) 안이면 노드 로컬 +x 방향으로
## 고정 가속 accel(px/s², 연료 안 씀)을 받는다. 방향은 노드 rotation으로 돌린다(맞바람 = 180°).
## StageBase._wind_accel()이 중력과 같은 자리(sim_step 전)에서 더해 속도 상한이 그대로 걸린다(시뮬 sim17 `wind`).
## 능력 무효 아이템 대상(is_ability_object): ability_on=false면 바람이 없고 띠가 회색으로 옅어진다.
## 그림(보라 띠 + 바람 방향으로 흐르는 초록 울타리 줄 + 화살촉 점)은 _draw, sim_tick(t)으로만 움직인다.

## T118b: 기믹 설치탄 포대(Turret kind DEPLOY)의 자식 "Payload"면 부모 deploy_on(frame)이 참인 동안만 판정·그림이 켜지고, 아이템 대상이 아니다.

const GROUP := "wind_belt"
const PREY_GROUP := "collapse_prey"  # StageBase.COLLAPSE_PREY_GROUP (T161b)
const HOLE_GROUP := "collapse"  # StageBase.COLLAPSE_GROUP
const C_HYPER_BAND := Color(0.02, 0.01, 0.0)
const ITEM_GROUP := "item_target"
const C_BAND := Color(0.71, 0.48, 1.0)
const C_FENCE := Color(0.5, 1.0, 0.66)
const C_OFF := Color(0.6, 0.62, 0.7)
## 태양풍(T136b) 강화 표시·화살 색.
const C_SOLAR := Color(1.0, 0.84, 0.45)
const C_SOLAR_ARROW := Color(1.0, 0.95, 0.78)
## 태양풍 폭풍(능력 켜짐) 띠·울타리 색: 짙은 주황·호박(2026-12-20 사람: 원본 보라 띠와 한눈에 구분). 무효면 원본 색.
const C_SOLAR_BAND := Color(1.0, 0.5, 0.08)
const C_SOLAR_FENCE := Color(1.0, 0.72, 0.25)
## 그림 흐름 속도(px/s, 판정과 무관).
const FLOW := 70.0
const FENCE_GAP := 22.0
const ARROW_GAP := 56.0

## 띠 크기: x = 길이(바람 방향), y = 폭.
@export var size := Vector2(320, 120):
	set(value):
		size = value
		body_radius = minf(size.x, size.y) * 0.5
		queue_redraw()
@export var accel := BodyClass.WIND_ACCEL
## 태양풍 폭풍(T136b, 강화판): 가속 × BodyClass.SOLAR_WIND, 화살이 빽빽·빠름 + 긴 변 바깥 끊긴 줄.
## 능력 무효면 끄지 않고 일반 바람 띠(accel 그대로)로 내려간다. 시뮬 sim35 `wind` 항목 strong=True.
@export var strong := false:
	set(value):
		strong = value
		queue_redraw()
## 강착류 띠(T161f, 150 초강화판): 가속 × BodyClass.ACCRETION_WIND, 붕괴 블랙홀이 있으면 띠가 블랙홀 쪽으로 휜 호 띠
## (곡률 반지름 bend_r, 중심선 = 원점을 지나 +x에 접하는 호, 호 길이 = size.x, 가속 = 그 자리 접선). 검은 띠 + 주황 테.
## 능력 무효 = 바람 없음(태양풍과 같음). 붕괴 블랙홀에 닿으면 삼켜짐(collapse_prey, collapse_body = 길이/2). 시뮬 sim44 `wind` hyper=True.
@export var hyper := false:
	set(value):
		hyper = value
		queue_redraw()
@export var bend_r := 360.0

var ability_on := true:
	set(value):
		ability_on = value
		queue_redraw()

## ItemMark·HUD 클릭 크기(중력원의 body_radius와 같은 자리).
var body_radius := 60.0
var _t := 0.0
var _f := 0
## 설치탄 포대(부모, T118b). null이면 늘 켜진 평소 띠.
var _dep: Node = null
## T161f 휨 방향: 0 = 아직 모름, 2 = 곧음(블랙홀 없음), ±1 = 곡률 중심이 로컬 ±y.
var _bs := 0


func _ready() -> void:
	body_radius = minf(size.x, size.y) * 0.5
	if Engine.is_editor_hint():
		return
	var par := get_parent()
	if par != null and par.has_method("is_deployer") and par.is_deployer():
		_dep = par
	add_to_group(GROUP)
	if _dep == null:
		add_to_group(ITEM_GROUP)
	if hyper:
		add_to_group(PREY_GROUP)
	add_to_group("sim_mover")


func deploy_kind() -> String:
	return "wind"


func is_ability_object() -> bool:
	return true


## 우주선 중심이 띠 안인가. 능력이 꺼졌으면 늘 false.
func in_zone(world_pos: Vector2) -> bool:
	if not ability_on:
		return false
	if _dep != null and not _dep.deploy_on(_f):
		return false
	var l := to_local(world_pos)
	var s := bend_side()
	if s != 0:
		var q := l - Vector2(0.0, s * bend_r)
		return absf(q.length() - bend_r) < size.y * 0.5 and absf(atan2(q.x, -s * q.y)) * bend_r < size.x * 0.5
	return absf(l.x) < size.x * 0.5 and absf(l.y) < size.y * 0.5


## 바람 가속(전역 벡터). in_zone 검사는 부르는 쪽(StageBase)이 한다.
func wind_accel(world_pos: Vector2) -> Vector2:
	if hyper and ability_on:
		var dl := Vector2.RIGHT
		var s := bend_side()
		if s != 0:
			var q := to_local(world_pos) - Vector2(0.0, s * bend_r)
			var ph := atan2(q.x, -s * q.y)
			dl = Vector2(cos(ph), s * sin(ph))
		return global_transform.basis_xform(dl).normalized() * accel * BodyClass.ACCRETION_WIND
	return global_transform.x.normalized() * (accel * BodyClass.SOLAR_WIND if strong_active() else accel)


## T161f 휨: 0 = 곧음, ±1 = 곡률 중심 (0, ±bend_r)(블랙홀이 있는 쪽). 블랙홀 자리는 고정이라 처음 한 번 정한다.
func bend_side() -> int:
	if not hyper or not ability_on:
		return 0
	if _bs == 0:
		if not is_inside_tree() or Engine.is_editor_hint():
			return 0
		_bs = 2
		var h := get_tree().get_first_node_in_group(HOLE_GROUP) as Node2D
		if h != null:
			_bs = 1 if to_local(h.global_position).y >= 0.0 else -1
	return 0 if _bs == 2 else _bs


## T161f 붕괴 블랙홀이 삼키는 기준(중심 거리 − 이 값 ≤ 지평선). StageBase가 collapse_prey 그룹만 본다.
func collapse_body() -> float:
	return size.x * 0.5


## 곧은 띠 로컬 점 (u, v) → 호 띠 점(휨이 없으면 그대로).
func _bend_pt(p: Vector2) -> Vector2:
	var s := bend_side()
	if s == 0:
		return p
	var ph := p.x / bend_r
	return Vector2(0.0, s * bend_r) + (bend_r - s * p.y) * Vector2(sin(ph), -s * cos(ph))


## 곧은 선분 a → b를 n조각으로 휘어 그린다.
func _bline(a: Vector2, b: Vector2, c: Color, w: float, n := 1) -> void:
	if bend_side() == 0 or n <= 1:
		draw_line(_bend_pt(a), _bend_pt(b), c, w, true)
		return
	var pts := PackedVector2Array()
	for i in n + 1:
		pts.append(_bend_pt(a.lerp(b, float(i) / n)))
	draw_polyline(pts, c, w, true)


## 강화가 걸렸나(태양풍 + 능력 무효 아님).
func strong_active() -> bool:
	return strong and ability_on


func sim_tick(t: float) -> void:
	_t = t
	_f = roundi(t * 60.0)
	if _dep != null:
		visible = _dep.deploy_on(_f)
	queue_redraw()


func _draw() -> void:
	var hx := size.x * 0.5
	var hy := size.y * 0.5
	var rect := Rect2(-hx, -hy, size.x, size.y)
	if not ability_on:
		draw_rect(rect, Color(C_OFF, 0.05))
		draw_line(Vector2(-hx, -hy), Vector2(hx, -hy), Color(C_OFF, 0.3), 1.5, true)
		draw_line(Vector2(-hx, hy), Vector2(hx, hy), Color(C_OFF, 0.3), 1.5, true)
		return
	var st0 := strong_active() or hyper
	var cb: Color = BodyClass.COLLAPSE_ACC if hyper else (C_SOLAR_BAND if st0 else C_BAND)
	var cfe: Color = BodyClass.COLLAPSE_ACC if hyper else (C_SOLAR_FENCE if st0 else C_FENCE)
	var nseg := maxi(2, int(size.x / 12.0))
	if hyper:
		# 검은 띠(바탕 별을 가림) + 주황 옅은 칠: 호를 nseg 조각 다각형으로.
		var poly := PackedVector2Array()
		for i in nseg + 1:
			poly.append(_bend_pt(Vector2(-hx + size.x * i / nseg, -hy)))
		for i in nseg + 1:
			poly.append(_bend_pt(Vector2(hx - size.x * i / nseg, hy)))
		draw_colored_polygon(poly, Color(C_HYPER_BAND, 0.72))
		draw_colored_polygon(poly, Color(cb, 0.07))
	else:
		draw_rect(rect, Color(cb, 0.14 if st0 else 0.08))
	# 긴 두 변 = 판정 경계. 짧은 두 변은 점선 느낌의 옅은 선.
	_bline(Vector2(-hx, -hy), Vector2(hx, -hy), Color(cb, 0.75 if hyper else 0.6), 2.0, nseg)
	_bline(Vector2(-hx, hy), Vector2(hx, hy), Color(cb, 0.75 if hyper else 0.6), 2.0, nseg)
	_bline(Vector2(-hx, -hy), Vector2(-hx, hy), Color(cb, 0.22), 1.0)
	_bline(Vector2(hx, -hy), Vector2(hx, hy), Color(cb, 0.22), 1.0)
	# 울타리 줄: 바람 방향(+x)으로 흐르고, 띠 양 끝에서 옅어진다. 줄마다 높이가 다르고 아래쪽만 옅게 칠한다
	# (꽉 찬 진한 줄은 창살·벽으로 읽혔다 — T65 커튼과 같은 교훈).
	var off := fposmod(_t * FLOW, FENCE_GAP)
	var x := -hx + off
	var i := int(floor(_t * FLOW / FENCE_GAP))
	# 줄·끊긴 줄·화살촉을 종류마다 한 번에 그린다(렉 2026-12-28).
	var f_pts := PackedVector2Array()
	var f_col := PackedColorArray()
	var t_pts := PackedVector2Array()
	var t_col := PackedColorArray()
	while x < hx:
		var u := (x + hx) / size.x
		var fade := clampf(minf(u, 1.0 - u) * 6.0, 0.0, 1.0)
		var k := float(posmod(i, 5))
		var top := hy * (0.1 - 0.12 * k)
		f_pts.append(_bend_pt(Vector2(x, top)))
		f_pts.append(_bend_pt(Vector2(x, hy * 0.85)))
		f_col.append(Color(cfe, 0.13 * fade))
		t_pts.append(_bend_pt(Vector2(x, top)))
		t_pts.append(_bend_pt(Vector2(x, top + 8.0)))
		t_col.append(Color(cfe, 0.4 * fade))
		x += FENCE_GAP
		i -= 1
	if not f_pts.is_empty():
		draw_multiline_colors(f_pts, f_col, 3.0, true)
		draw_multiline_colors(t_pts, t_col, 2.0, true)
	# 화살촉 점 줄(은하수 길 말투): 가운데 줄 하나 + 폭이 넓으면 위아래 줄.
	var rows: Array[float] = [0.0]
	if size.y >= 100.0:
		rows = [-hy * 0.5, 0.0, hy * 0.5]
	var st := strong_active() or (hyper and ability_on)
	var agap := ARROW_GAP * (0.5 if st else 1.0)
	if st:
		# 강화 표시: 긴 두 변 바깥 6px 끊긴 줄(용암·액체질소 끊긴 링과 같은 말투).
		var d_pts := PackedVector2Array()
		var dx := -hx
		while dx < hx:
			for sy in [-1.0, 1.0]:
				d_pts.append(_bend_pt(Vector2(dx, sy * (hy + 6.0))))
				d_pts.append(_bend_pt(Vector2(minf(dx + 10.0, hx), sy * (hy + 6.0))))
			dx += 20.0
		draw_multiline(d_pts, Color(cb if hyper else C_SOLAR, 0.65), 2.0, true)
	var aoff := fposmod(_t * FLOW * 1.6 * ((3.0 if hyper else 2.0) if st else 1.0), agap)
	var a_pts := PackedVector2Array()
	var a_col := PackedColorArray()
	var a_idx := PackedInt32Array()
	for r in rows.size():
		var y: float = rows[r]
		var ax := -hx + fposmod(aoff + r * agap * 0.5, agap)
		while ax < hx - 4.0:
			var u := (ax + hx) / size.x
			var fade := clampf(minf(u, 1.0 - u) * 6.0, 0.0, 1.0)
			var tip := Vector2(ax + 7.0, y)
			var ca: Color = Color(1.0, 0.86, 0.66) if hyper else (C_SOLAR_ARROW if st else Color(0.88, 1.0, 0.92))
			var b0 := a_pts.size()
			a_pts.append_array([_bend_pt(tip), _bend_pt(tip + Vector2(-12, -8)), _bend_pt(tip + Vector2(-7, 0)), _bend_pt(tip + Vector2(-12, 8))])
			for q in 4:
				a_col.append(Color(ca, 0.9 * fade))
			a_idx.append_array([b0, b0 + 1, b0 + 2, b0, b0 + 2, b0 + 3])
			ax += agap
	if not a_idx.is_empty():
		RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), a_idx, a_pts, a_col)
