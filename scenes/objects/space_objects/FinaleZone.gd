extends Node2D

## 피날레 구간(T85): 퍼즐을 푼 뒤의 볼거리. 사람 결정(2026-12-09): 새 피날레는 ride = true(진짜 물리, 아래 export)로 만든다.
## 아래 경로·볼거리 설명은 ride = false(T85 경로 모드, 테스트 씬)일 때다. 우주선 중심이 진입 원(radius)에 들어온 프레임에 StageBase가 WIN을 확정하고
## (기록·리플레이 frames), 그 뒤 추진·충돌·맵 밖을 무시한 채 우주선을 이 경로로 Goal까지 자동으로 옮긴다(StageBase._finale_step).
## 경로 = [진입 순간 우주선 위치, 진행 방향으로 한 점] + boosters 빔 지나는 점 + points(노드 기준 오프셋) + Goal
## → 균일 Catmull-Rom(은하수 길과 같은 식). boosters가 있으면 빔 안에서만 빨라진다(엔진 불꽃 없음, 빔이 밀어 줌).
## 그림은 모두 _draw: 진입 전 = 없음(show_gate면 숨 쉬는 진입 원), 진입 뒤 = 경로 빛줄기·지난 빔 타오름·빛 고리·번개·별똥별·Goal 섬광.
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

const C_JET := Color(0.55, 0.8, 1.0)
const JET_FLARE_F := 24  # 지나간 블루 빔이 밝게 타오르는 프레임
const BOOST_WIN := 34.0  # 빔 지나는 점 앞뒤 이 거리(px) 안에서 가속

## 진입 원 반경(우주선 중심 기준 판정). show_gate가 false면 그리지 않는다(사람 결정 2026-12-09: 피날레는 "보이는 지점"이 아니라
## 실제 기믹을 타고 가는 길이다 → 진입 판정은 보이지 않게, 눈에 보이는 건 boosters).
@export var radius := 48.0
@export var show_gate := false
## 피날레 기믹(스테이지 직속 블루 제트 AbilityPlanet 경로, 지나는 순서대로). 경로가 각 빔 안을 지나고, 지날 때 그 빔이 밀어 빨라진다.
## 이 행성들은 피날레 전용 무대 장치라 출발 전에 중력·능력·충돌을 끈다(퍼즐 길을 바꾸지 않는다). GravityViz는 달지 않는다.
@export var boosters: Array[NodePath] = []
## 빔 하나를 지날 때 가속(px/s²)과 피날레 최고 속력. boosters가 있을 때만 쓴다(없으면 BodyClass.FINALE_* 고르게 가속).
@export var boost_accel := 2600.0
@export var boost_max_speed := 980.0
## 진짜 물리 피날레(사람 결정 2026-12-09): true면 정해진 경로·볼거리 없이, 진입 뒤에도 우주선이 게임 물리 그대로
## (중력·바람·블루 빔 등) 날아 Goal까지 간다. 입력·실패(충돌·위험·맵 밖)만 무시한다. boosters는 진입 순간 켜진다.
## 속도 상한은 ride_max_speed로 풀린다. ride_max_frames 안에 Goal에 못 닿으면 그대로 결과로 넘어간다(실패 없음).
@export var ride := false
@export var ride_max_speed := 900.0
@export var ride_max_frames := 600
## 경로 조절점(노드 기준 오프셋). boosters 다음, Goal 앞에 붙는다. 비워도 된다.
@export var points := PackedVector2Array()

var _jets: Array = []  # boosters 노드
var _jet_s := PackedFloat64Array()  # 빔 지나는 점마다 경로 위 거리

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
	for p in boosters:
		var n := get_node_or_null(p)
		if n != null:
			_jets.append(n)
	# 행성 _ready가 그룹에 들어간 뒤에 뺀다(형제 순서와 상관없이).
	_disarm_jets.call_deferred()
	queue_redraw()


## 피날레 무대 장치는 퍼즐 중에 아무 영향이 없다: 중력·능력(빔 가속)·충돌·아이템 대상에서 뺀다.
func _disarm_jets() -> void:
	for j in _jets:
		j.remove_from_group(Gravity.GROUP)
		j.remove_from_group("ability_planet")
		j.collision_layer = 0
		j.set_deferred("monitoring", false)


## 진짜 물리 피날레 진입 순간: 무대 장치를 진짜 기믹으로 켠다(중력·능력). 충돌은 켜지 않는다(피날레는 실패가 없다).
func arm_jets() -> void:
	active = true
	for j in _jets:
		j.add_to_group(Gravity.GROUP)
		j.add_to_group("ability_planet")
	queue_redraw()


## 블루 빔 안에서 경로가 지날 점(행성 중심에서 빔 방향으로 몸체와 빔 끝 사이).
static func jet_pass_point(j: Node2D) -> Vector2:
	var d := Vector2.from_angle(deg_to_rad(j.jet_dir_deg))
	var a: float = j.body_radius
	var b: float = j.beam_end()
	return j.global_position + d * (a + (b - a) * 0.7)


## 피날레 한 프레임의 속력. boosters가 있으면 빔 안에서만 빨라진다(빔이 밀어 준다). 없으면 T85 그대로 고르게.
func next_speed(v: float, s: float, dt: float) -> float:
	if _jets.is_empty():
		return move_toward(v, BodyClass.FINALE_SPEED, BodyClass.FINALE_ACCEL * dt)
	for js in _jet_s:
		if absf(s - js) < BOOST_WIN:
			return minf(v + boost_accel * dt, boost_max_speed)
	return v


## 블루 빔이 밀어 주는 피날레면 우주선 엔진 불꽃을 켜지 않는다.
func ship_thrusts() -> bool:
	return _jets.is_empty()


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
	var mids := PackedVector2Array()
	for j in _jets:
		mids.append(jet_pass_point(j) - global_position)
	mids.append_array(points)
	var first: Vector2 = mids[0] if mids.size() > 0 else _goal_local
	if ship_vel.length_squared() > 1.0:
		ctrl.append(p0 + ship_vel.normalized() * minf(70.0, p0.distance_to(first) * 0.4))
	var ctrl_first := ctrl.size()
	ctrl.append_array(mids)
	ctrl.append(_goal_local)
	_build(ctrl)
	_ctrl_s = PackedFloat64Array()
	_ctrl_pass = PackedInt32Array()
	_jet_s = PackedFloat64Array()
	for i in mids.size():
		var cs := _cum[(ctrl_first + i) * BodyClass.FINALE_SUBDIV]
		_ctrl_s.append(cs)
		_ctrl_pass.append(-1)
		if i < _jets.size():
			_jet_s.append(cs)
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
	if ride:
		return
	if not active:
		if show_gate:
			_draw_gate(1.0)
		return
	# 진입 원은 터지듯 커지며 사라진다.
	var g := clampf(1.0 - _age / 30.0, 0.0, 1.0)
	if show_gate and g > 0.0:
		draw_arc(Vector2.ZERO, radius + _age * 5.0, 0.0, TAU, 48, Color(C_GOLD, 0.7 * g), 4.0, true)
		draw_arc(Vector2.ZERO, radius * 0.6 + _age * 3.0, 0.0, TAU, 40, Color(C_WHITE, 0.6 * g), 2.0, true)
	_draw_trail()
	for i in _ctrl_s.size():
		if _ctrl_pass[i] >= 0:
			var at: Vector2 = sample(_ctrl_s[i])[0] - global_position
			if i < _jets.size():
				_draw_jet_flare(_jets[i], _age - _ctrl_pass[i])
				_draw_burst(at, _age - _ctrl_pass[i], 1.0, C_JET)
			else:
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


## 우주선이 지나간 블루 빔: 빔 전체가 하얗게 타오르며 밀어 낸 뒤 가라앉는다.
func _draw_jet_flare(j: Node2D, a: int) -> void:
	if a >= JET_FLARE_F:
		return
	var k := 1.0 - float(a) / JET_FLARE_F
	var d := Vector2.from_angle(deg_to_rad(j.jet_dir_deg))
	var c: Vector2 = j.global_position - global_position
	var a0: Vector2 = c + d * float(j.body_radius)
	var a1: Vector2 = c + d * (float(j.beam_end()) + 30.0 * k)
	draw_line(a0, a1, Color(C_JET, 0.3 * k), 34.0 * k + 6.0, true)
	draw_line(a0, a1, Color(C_JET, 0.7 * k), 14.0 * k + 3.0, true)
	draw_line(a0, a1, Color(C_WHITE, 0.95 * k), 4.0, true)
	draw_circle(c, float(j.body_radius) + 10.0 * k, Color(C_JET, 0.25 * k))


func _draw_burst(at: Vector2, a: int, size: float, col: Color = C_GOLD) -> void:
	if a >= BURST_F:
		return
	var k := 1.0 - float(a) / BURST_F
	var r := (12.0 + a * 2.6) * size
	draw_arc(at, r, 0.0, TAU, 40, Color(col, 0.85 * k), 3.0 * k + 1.0, true)
	draw_circle(at, 16.0 * size * k, Color(C_WHITE, 0.55 * k))
	# 고리 바깥으로 튀는 짧은 불티.
	for j in 8:
		var d := Vector2.RIGHT.rotated(TAU * j / 8.0 + 0.4)
		draw_line(at + d * (r + 3.0), at + d * (r + 3.0 + 12.0 * size * k), Color(C_WHITE, 0.85 * k), 2.0, true)
