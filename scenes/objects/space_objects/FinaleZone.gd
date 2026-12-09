extends Node2D

## 피날레 구간(T85): 퍼즐을 푼 뒤의 볼거리. 우주선 중심이 진입 원(radius)에 들어온 프레임에 StageBase가 WIN을 확정하고
## (기록·리플레이 frames), 그 뒤 추진·충돌·맵 밖을 무시한 채 우주선을 이 경로로 Goal까지 자동으로 옮긴다(StageBase._finale_step).
## 경로 = [진입 순간 우주선 위치, 진행 방향으로 한 점] + points(노드 기준 오프셋) + Goal → 균일 Catmull-Rom(은하수 길과 같은 식).
## 그림은 모두 _draw: 진입 전 = 숨 쉬는 진입 원, 진입 뒤 = 경로 빛줄기·조절점 빛 고리·번개·별똥별·Goal 섬광.
## 볼거리는 진입 뒤 프레임 수(age)만으로 정해진다(결정적). 노드는 돌리거나 키우지 않는다.

const C_GOLD := Color(1.0, 0.86, 0.52)
const C_WHITE := Color(1.0, 0.98, 0.92)
const C_BOLT := Color(0.52, 0.72, 1.0)
const C_METEOR := Color(0.95, 0.93, 1.0)
const TRAIL_FADE := 900.0  # 빛줄기가 옅어지는 거리(px)
const BURST_F := 42  # 빛 고리 수명(프레임)
const BOLT_EVERY := 5
const BOLT_LIFE := 7
const METEOR_EVERY := 8
const METEOR_LIFE := 38
const METEOR_SPEED := 22.0  # px/프레임

## 진입 원 반경(우주선 중심 기준 판정 = 그려진 원).
@export var radius := 48.0
## 경로 조절점(노드 기준 오프셋). 진입 위치와 Goal 사이의 볼거리 길. 비워도 된다(바로 Goal).
@export var points := PackedVector2Array()

var active := false
var length := 0.0
var _poly := PackedVector2Array()  # 노드 기준
var _cum := PackedFloat64Array()
var _ctrl_s := PackedFloat64Array()  # 조절점(points)마다 경로 위 거리
var _ctrl_pass := PackedInt32Array()  # 지난 age(-1 = 아직)
var _goal_local := Vector2.ZERO
var _s := 0.0
var _age := 0
var _done_age := -1
var _t := 0.0
var _bolts: Array = []  # [age, PackedVector2Array]
var _meteors: Array = []  # [age, 시작점, 방향]


func _ready() -> void:
	add_to_group("finale_zone")
	add_to_group("sim_mover")
	queue_redraw()


func sim_tick(t: float) -> void:
	_t = t
	if not active:
		queue_redraw()


func contains(world_pos: Vector2) -> bool:
	return world_pos.distance_to(global_position) < radius


## 진입 프레임에 StageBase가 부른다. 경로를 만든다.
func begin(ship_pos: Vector2, ship_vel: Vector2, goal_pos: Vector2) -> void:
	active = true
	var p0 := ship_pos - global_position
	_goal_local = goal_pos - global_position
	var ctrl := PackedVector2Array([p0])
	var first: Vector2 = points[0] if points.size() > 0 else _goal_local
	if ship_vel.length_squared() > 1.0:
		ctrl.append(p0 + ship_vel.normalized() * minf(70.0, p0.distance_to(first) * 0.4))
	var ctrl_first := ctrl.size()
	for p in points:
		ctrl.append(p)
	ctrl.append(_goal_local)
	_build(ctrl)
	_ctrl_s = PackedFloat64Array()
	_ctrl_pass = PackedInt32Array()
	for i in points.size():
		_ctrl_s.append(_cum[(ctrl_first + i) * BodyClass.FINALE_SUBDIV])
		_ctrl_pass.append(-1)
	queue_redraw()


func _build(ctrl: PackedVector2Array) -> void:
	_poly = PackedVector2Array([ctrl[0]])
	var n := ctrl.size()
	for i in n - 1:
		var p := ctrl[maxi(i - 1, 0)]
		var a := ctrl[i]
		var b := ctrl[i + 1]
		var q := ctrl[mini(i + 2, n - 1)]
		for k in range(1, BodyClass.FINALE_SUBDIV + 1):
			var u := float(k) / BodyClass.FINALE_SUBDIV
			var u2 := u * u
			var u3 := u2 * u
			_poly.append(0.5 * (2.0 * a + (b - p) * u + (2.0 * p - 5.0 * a + 4.0 * b - q) * u2 + (-p + 3.0 * a - 3.0 * b + q) * u3))
	_cum = PackedFloat64Array([0.0])
	for i in range(1, _poly.size()):
		_cum.append(_cum[i - 1] + (_poly[i] - _poly[i - 1]).length())
	length = _cum[_cum.size() - 1]


## 경로 위 거리 s의 [세계 위치, 접선 방향].
func sample(s: float) -> Array:
	s = clampf(s, 0.0, length)
	var i := _cum.bsearch(s)
	i = clampi(i, 1, _poly.size() - 1)
	var seg := _cum[i] - _cum[i - 1]
	var u := 0.0 if seg <= 0.0 else (s - _cum[i - 1]) / seg
	var d := _poly[i] - _poly[i - 1]
	var dir := d.normalized() if d.length_squared() > 0.0 else Vector2.RIGHT
	return [global_position + _poly[i - 1].lerp(_poly[i], u), dir]


## StageBase._finale_step이 매 프레임 부른다(s = 지금 경로 위 거리, age = 진입 뒤 프레임, done = Goal 도착).
func set_progress(s: float, age: int, done: bool) -> void:
	_s = s
	_age = age
	if done and _done_age < 0:
		_done_age = age
	for i in _ctrl_s.size():
		if _ctrl_pass[i] < 0 and s >= _ctrl_s[i]:
			_ctrl_pass[i] = age
	var here: Array = sample(s)
	var pos: Vector2 = here[0] - global_position
	var dir: Vector2 = here[1]
	if _done_age < 0 and age % BOLT_EVERY == 0:
		_bolts.append([age, _bolt(pos + dir * 140.0, dir, age)])
	# 별똥별은 결과 패널 전에 모두 사라지게 도착 뒤 (HOLD − 수명)까지만 만든다.
	if age % METEOR_EVERY == 0 and (_done_age < 0 or age - _done_age <= BodyClass.FINALE_HOLD - METEOR_LIFE):
		var hx := _h(age * 7 + 1) * 2.0 - 1.0
		var start := pos + Vector2(hx * 520.0 + 260.0, -380.0 - _h(age * 7 + 2) * 80.0)
		var ang := deg_to_rad(118.0 + _h(age * 7 + 3) * 22.0)
		_meteors.append([age, start, Vector2.RIGHT.rotated(ang)])
	_bolts = _bolts.filter(func(b: Array) -> bool: return age - int(b[0]) < BOLT_LIFE)
	_meteors = _meteors.filter(func(m: Array) -> bool: return age - int(m[0]) < METEOR_LIFE)
	queue_redraw()


## 결정적 0~1 해시.
static func _h(i: int) -> float:
	return fposmod(sin(float(i) * 12.9898) * 43758.5453, 1.0)


## 경로 옆(왼쪽·오른쪽 번갈아)에서 위로 내리치는 지그재그 번개.
func _bolt(anchor: Vector2, dir: Vector2, age: int) -> PackedVector2Array:
	var side := 1.0 if (age / BOLT_EVERY) % 2 == 0 else -1.0
	var normal := dir.orthogonal() * side
	var foot := anchor + normal * (70.0 + _h(age * 3 + 11) * 80.0)
	var top := foot + Vector2((_h(age * 3 + 12) - 0.5) * 120.0, -170.0 - _h(age * 3 + 13) * 90.0)
	var pts := PackedVector2Array([top])
	for k in range(1, 7):
		var u := k / 7.0
		var jit := (_h(age * 31 + k) - 0.5) * 34.0
		pts.append(top.lerp(foot, u) + (foot - top).orthogonal().normalized() * jit)
	pts.append(foot)
	return pts


func _draw() -> void:
	if not active:
		_draw_gate(1.0)
		return
	# 진입 원은 터지듯 커지며 사라진다.
	var g := clampf(1.0 - _age / 30.0, 0.0, 1.0)
	if g > 0.0:
		draw_arc(Vector2.ZERO, radius + _age * 5.0, 0.0, TAU, 48, Color(C_GOLD, 0.7 * g), 4.0, true)
		draw_arc(Vector2.ZERO, radius * 0.6 + _age * 3.0, 0.0, TAU, 40, Color(C_WHITE, 0.6 * g), 2.0, true)
	_draw_trail()
	for i in _ctrl_s.size():
		if _ctrl_pass[i] >= 0:
			var at: Vector2 = sample(_ctrl_s[i])[0] - global_position
			_draw_burst(at, _age - _ctrl_pass[i], 1.0)
	for b in _bolts:
		var k := 1.0 - float(_age - int(b[0])) / BOLT_LIFE
		var pts: PackedVector2Array = b[1]
		draw_polyline(pts, Color(C_BOLT, 0.22 * k), 14.0, true)
		draw_polyline(pts, Color(C_BOLT, 0.6 * k), 5.0, true)
		draw_polyline(pts, Color(C_WHITE, 0.95 * k), 2.0, true)
		draw_circle(pts[pts.size() - 1], 14.0 * k, Color(C_BOLT, 0.35 * k))
		draw_circle(pts[pts.size() - 1], 6.0 * k, Color(C_WHITE, 0.8 * k))
	for m in _meteors:
		var a := _age - int(m[0])
		var head: Vector2 = m[1] + m[2] * (a * METEOR_SPEED)
		var k := sin(PI * float(a) / METEOR_LIFE)
		for j in 6:
			var t0 := float(j) / 6.0
			var t1 := float(j + 1) / 6.0
			draw_line(head - m[2] * (110.0 * t0), head - m[2] * (110.0 * t1), Color(C_METEOR, 0.85 * k * (1.0 - t0)), 3.0 * (1.0 - t0) + 0.5, true)
		draw_circle(head, 2.5, Color(C_WHITE, k))
	if _done_age >= 0:
		_draw_burst(_goal_local, _age - _done_age, 1.8)


func _draw_gate(alpha: float) -> void:
	var breath := 0.5 + 0.5 * sin(_t * 3.0)
	draw_circle(Vector2.ZERO, radius, Color(C_GOLD, 0.05 + 0.04 * breath))
	var dashes := 16
	var spin := _t * 0.6
	for i in dashes:
		var a0 := spin + TAU * i / dashes
		draw_arc(Vector2.ZERO, radius, a0, a0 + TAU / dashes * 0.55, 6, Color(C_GOLD, (0.45 + 0.25 * breath) * alpha), 2.5, true)
	draw_arc(Vector2.ZERO, radius * 0.62, -spin * 1.3, -spin * 1.3 + TAU, 32, Color(C_WHITE, 0.18 * alpha), 1.5, true)
	# 안쪽 네 갈래 반짝임.
	var r := 7.0 + 3.0 * breath
	for d in [Vector2.RIGHT, Vector2.DOWN]:
		draw_line(-d * r, d * r, Color(C_WHITE, 0.6 * alpha), 2.0, true)


func _draw_trail() -> void:
	var n := _cum.bsearch(_s)
	n = clampi(n, 1, _poly.size() - 1)
	var head: Vector2 = sample(_s)[0] - global_position
	var fade := 1.0
	if _done_age >= 0:
		fade = clampf(1.0 - (_age - _done_age) / float(BodyClass.FINALE_HOLD), 0.0, 1.0)
	if fade <= 0.0:
		return
	# 층마다 polyline 하나(꼭짓점 색) — 선분을 따로 그리면 이음매에서 반투명이 겹쳐 줄무늬가 생긴다.
	var pts := PackedVector2Array()
	var ks := PackedFloat32Array()
	for i in n:
		pts.append(_poly[i])
		ks.append(clampf(1.0 - (_s - _cum[i]) / TRAIL_FADE, 0.08, 1.0) * fade)
	pts.append(head)
	ks.append(fade)
	for layer in [[C_GOLD, 0.14, 22.0], [C_GOLD, 0.35, 9.0], [C_WHITE, 0.9, 2.5]]:
		var cols := PackedColorArray()
		for k in ks:
			cols.append(Color(layer[0], layer[1] * k))
		draw_polyline_colors(pts, cols, layer[2], true)


func _draw_burst(at: Vector2, a: int, size: float) -> void:
	if a >= BURST_F:
		return
	var k := 1.0 - float(a) / BURST_F
	var r := (12.0 + a * 2.6) * size
	draw_arc(at, r, 0.0, TAU, 40, Color(C_GOLD, 0.85 * k), 3.0 * k + 1.0, true)
	draw_circle(at, 16.0 * size * k, Color(C_WHITE, 0.55 * k))
	# 고리 바깥으로 튀는 짧은 불티.
	for j in 8:
		var d := Vector2.RIGHT.rotated(TAU * j / 8.0 + 0.4)
		draw_line(at + d * (r + 3.0), at + d * (r + 3.0 + 12.0 * size * k), Color(C_WHITE, 0.85 * k), 2.0, true)
