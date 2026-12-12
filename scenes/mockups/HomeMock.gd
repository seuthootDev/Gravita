extends "res://scenes/startScreen/StartScreen.gd"

## 홈 화면 오른쪽 그림 시안(사람 요청 2026-12-13): 관측도(격자·동심원·궤적선) 대신 게임 안 그림(SVG)이 조금씩 살아 움직인다.
## 왼쪽 메뉴·글자는 StartScreen 그대로. variant 0 = A 스윙바이, 1 = B 기믹 모음, 2 = C 출발 직전.
## 고르면 StartScreen에 옮긴다(시안은 비교용, 게임 흐름에는 안 쓰인다).

@export var variant := 0

const STARFIELD := preload("res://materials/starfield_bg.tres")

var _t := 0.0
var _art: Node2D
## [node, base_pos, bob_amp, bob_speed, phase, spin]
var _floaters: Array = []
var _ship_m: Node2D
var _flame: Sprite2D
var _trail: Array[Vector2] = []
var _moon: Node2D
var _goal: Sprite2D
var _sats: Array = []


func _ready() -> void:
	super._ready()
	# 아래 오른쪽 조작 안내가 그림 위에서도 읽히게 어두운 테두리.
	var keys: Label = get_child(get_child_count() - 1)
	keys.add_theme_constant_override("outline_size", 8)
	keys.add_theme_color_override("font_outline_color", Color(0.02, 0.02, 0.06, 0.9))
	# 관측도 바탕(격자·동심원·축)과 궤적·행성·우주선을 끄고 게임 별 바탕을 깐다.
	get_child(0).visible = false
	_orbit.visible = false
	var sky := ColorRect.new()
	sky.material = STARFIELD
	sky.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sky.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(sky)
	move_child(sky, 0)
	# 왼쪽 글자가 별 바탕 위에서도 읽히게 옅은 그늘.
	var shade := TextureRect.new()
	var g := Gradient.new()
	g.set_color(0, Color(0.03, 0.03, 0.07, 0.75))
	g.set_color(1, Color(0.03, 0.03, 0.07, 0.0))
	var gt := GradientTexture2D.new()
	gt.gradient = g
	gt.fill_from = Vector2(0, 0)
	gt.fill_to = Vector2(1, 0)
	shade.texture = gt
	shade.stretch_mode = TextureRect.STRETCH_SCALE
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	shade.anchor_bottom = 1.0
	shade.offset_right = 560
	add_child(shade)
	move_child(shade, 1)
	_art = Node2D.new()
	add_child(_art)
	move_child(_art, 2)
	_art.draw.connect(_draw_trail)
	match variant:
		0: _build_a()
		1: _build_b()
		_: _build_c()


func _sprite(path: String, px: float, pos: Vector2) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = load(path)
	s.scale = Vector2.ONE * (px / float(s.texture.get_width()))
	s.position = pos
	_art.add_child(s)
	return s


func _float(n: Node2D, amp: float, speed: float, phase: float, spin := 0.0) -> void:
	_floaters.append([n, n.position, amp, speed, phase, spin])


func _make_ship(px := 1.0) -> Node2D:
	var root := Node2D.new()
	_flame = Sprite2D.new()
	_flame.texture = load("res://assets/svg/ship/flame.svg")
	_flame.position = Vector2(-31, 0) * px
	_flame.scale = Vector2.ONE * 0.6 * px
	_flame.offset = Vector2(-0.0, 0)
	root.add_child(_flame)
	var body := Sprite2D.new()
	body.texture = load("res://assets/svg/ship/ship.svg")
	body.scale = Vector2.ONE * 0.6 * px
	root.add_child(body)
	_art.add_child(root)
	return root


# ── A 스윙바이: 큰 고리 행성 곁을 우주선이 휘어 돌아 Goal로. 지나간 길은 결과 화면과 같은 반투명 점선. ──
func _build_a() -> void:
	var c := Vector2(800, 330)
	var p := _sprite("res://assets/svg/planets/ringed.svg", 330, c)
	_float(p, 4.0, 0.35, 0.0)
	_moon = _sprite("res://assets/svg/space/moon.svg", 44, c)
	_goal = _sprite("res://assets/svg/ui/goal.svg", 54, Vector2(1060, 120))
	_ship_m = _make_ship(1.0)
	var sat := _sprite("res://assets/svg/space/sat_relay.svg", 30, Vector2(620, 520))
	_sats.append([sat, Vector2(620, 520), Vector2(14, -6), 0.0])


var _a_curve: Curve2D


func _a_path(u: float) -> Vector2:
	# 화면 아래에서 들어와 행성 왼쪽·위를 감아 돌고(근점) 오른쪽 위 Goal로 튕겨 나가는 스윙바이(손으로 맞춘 곡선).
	if _a_curve == null:
		_a_curve = Curve2D.new()
		var pts := [Vector2(575, 700), Vector2(592, 520), Vector2(628, 330), Vector2(705, 200),
			Vector2(830, 140), Vector2(950, 128), Vector2(1060, 120)]
		for i in pts.size():
			var prev: Vector2 = pts[maxi(i - 1, 0)]
			var nxt: Vector2 = pts[mini(i + 1, pts.size() - 1)]
			var tan := (nxt - prev) / 6.0
			_a_curve.add_point(pts[i], -tan, tan)
	var L := _a_curve.get_baked_length()
	# 근점(행성 위) 근처에서 빨라지는 느낌: 처음엔 천천히, 감아 돌며 빨라짐.
	var e := u * u * (1.6 - 0.6 * u)
	return _a_curve.sample_baked(e * L)


func _process_a(delta: float) -> void:
	var period := 11.0
	var u := fmod(_t, period) / period
	var travel := clampf((u - 0.05) / 0.80, 0.0, 1.0)
	var pos := _a_path(travel)
	var ahead := _a_path(minf(travel + 0.004, 1.0))
	_ship_m.position = pos
	_ship_m.rotation = (ahead - pos).angle()
	var a := clampf(minf(u - 0.03, 0.97 - u) * 14.0, 0.0, 1.0)
	_ship_m.modulate.a = a
	# 근점 부근에서만 짧게 분사(스윙바이 때 민다).
	var burn := pos.x > 610.0 and pos.x < 760.0 and pos.y < 380.0
	_flame.visible = burn
	_flame.scale.x = 0.6 * (0.8 + 0.25 * sin(_t * 40.0))
	if travel > 0.0 and travel < 1.0 and a > 0.5:
		if _trail.is_empty() or _trail[-1].distance_to(pos) > 9.0:
			_trail.append(pos)
	if u < 0.04:
		_trail.clear()
	# 달은 기울어진 타원 궤도(뒤로 갈 때는 행성 뒤).
	var mang := _t * 0.45
	_moon.position = Vector2(800, 330) + Vector2(cos(mang) * 235.0, sin(mang) * 62.0).rotated(-0.32)
	_moon.z_index = 1 if sin(mang) > 0.0 else -1
	_goal.scale = Vector2.ONE * (54.0 / 96.0) * (1.0 + 0.06 * sin(_t * 2.6))
	_goal.modulate.a = 0.75 + 0.25 * sin(_t * 2.6)
	_art.queue_redraw()


# ── B 기믹 모음: 게임에 나오는 물체들이 오른쪽에 둥둥 떠 각자 제 동작만 조금씩. ──
func _build_b() -> void:
	var bh := _sprite("res://assets/svg/space/blackhole.svg", 150, Vector2(930, 190))
	_float(bh, 3.0, 0.3, 0.2, 0.0)
	var sun := _sprite("res://assets/svg/space/sun.svg", 120, Vector2(690, 140))
	_float(sun, 5.0, 0.4, 1.1)
	var gas := _sprite("res://assets/svg/planets/gas.svg", 170, Vector2(760, 420))
	_float(gas, 6.0, 0.25, 2.0)
	var wh := _sprite("res://assets/svg/space/wormhole.svg", 84, Vector2(1060, 420))
	_float(wh, 4.0, 0.5, 0.7, -0.9)
	var pul := _sprite("res://assets/svg/space/pulsar.svg", 64, Vector2(1080, 90))
	_float(pul, 3.0, 0.6, 2.6, 1.6)
	var ice := _sprite("res://assets/svg/planets/ice.svg", 70, Vector2(560, 300))
	_float(ice, 5.0, 0.45, 3.3)
	var ast := _sprite("res://assets/svg/space/asteroid_a.svg", 40, Vector2(960, 560))
	_float(ast, 8.0, 0.35, 0.9, 0.4)
	var star := _sprite("res://assets/svg/space/star_pickup.svg", 38, Vector2(890, 330))
	_float(star, 6.0, 0.9, 0.0, 0.0)
	_goal = star
	_moon = _sprite("res://assets/svg/space/moon.svg", 30, Vector2(760, 420))
	var sat := _sprite("res://assets/svg/space/sat_telescope.svg", 40, Vector2(600, 520))
	_sats.append([sat, Vector2(600, 520), Vector2(10, -4), 0.0])
	_ship_m = _make_ship(1.1)
	_ship_m.position = Vector2(640, 220)
	_ship_m.rotation = -0.5
	_float(_ship_m, 7.0, 0.55, 1.7)


func _process_b(_delta: float) -> void:
	var mang := _t * 0.6
	_moon.position = Vector2(760, 420) + Vector2(cos(mang) * 130.0, sin(mang) * 38.0).rotated(0.25)
	_moon.z_index = 1 if sin(mang) > 0.0 else -1
	_flame.scale.x = 0.66 * (0.75 + 0.3 * sin(_t * 37.0))
	_flame.modulate.a = 0.6 + 0.4 * absf(sin(_t * 1.3))
	_goal.scale = Vector2.ONE * (38.0 / 64.0) * (1.0 + 0.1 * sin(_t * 3.0))


# ── C 출발 직전: 화면 오른쪽 아래를 꽉 채운 큰 행성 지평선 위에 우주선, 멀리 Goal과 달, 위성이 천천히 지나감. ──
func _build_c() -> void:
	var big := _sprite("res://assets/svg/planets/rocky.svg", 900, Vector2(980, 930))
	_float(big, 0.0, 0.0, 0.0, 0.012)
	_moon = _sprite("res://assets/svg/space/moon.svg", 60, Vector2(1010, 150))
	_float(_moon, 4.0, 0.3, 0.5)
	_goal = _sprite("res://assets/svg/ui/goal.svg", 46, Vector2(1090, 260))
	var s1 := _sprite("res://assets/svg/space/sat_station.svg", 56, Vector2(560, 200))
	_sats.append([s1, Vector2(560, 200), Vector2(16, 3), 0.0])
	var s2 := _sprite("res://assets/svg/space/sat_sail.svg", 40, Vector2(700, 80))
	_sats.append([s2, Vector2(700, 80), Vector2(12, 1.5), 9.0])
	_ship_m = _make_ship(1.7)
	_ship_m.position = Vector2(760, 400)
	_ship_m.rotation = deg_to_rad(-28.0)
	_float(_ship_m, 6.0, 0.7, 0.0)


func _process_c(_delta: float) -> void:
	# 분사는 숨 쉬듯 켜졌다 줄었다(출발 대기).
	var k := 0.5 + 0.5 * sin(_t * 1.1)
	_flame.scale = Vector2(0.6 * 1.7 * (0.55 + 0.6 * k + 0.08 * sin(_t * 41.0)), 0.6 * 1.7)
	_flame.modulate.a = 0.55 + 0.45 * k
	_goal.scale = Vector2.ONE * (46.0 / 96.0) * (1.0 + 0.07 * sin(_t * 2.4))
	_goal.modulate.a = 0.7 + 0.3 * sin(_t * 2.4)


func _process(delta: float) -> void:
	_t += delta
	for f in _floaters:
		var n: Node2D = f[0]
		n.position = f[1] + Vector2(0, sin(_t * f[3] * TAU * 0.5 + f[4]) * f[2])
		n.rotation += f[5] * delta
	for s in _sats:
		var n: Node2D = s[0]
		var loop := 26.0
		var u := fmod(_t + s[3], loop)
		n.position = s[1] + s[2] * u
		n.rotation = sin(_t * 0.4 + s[3]) * 0.15
		n.modulate.a = clampf(minf(u, loop - u) * 0.5, 0.0, 1.0)
	match variant:
		0: _process_a(delta)
		1: _process_b(delta)
		_: _process_c(delta)


func _draw_trail() -> void:
	# 결과 화면 궤적과 같은 결: 반투명 흰 점선.
	for i in range(_trail.size()):
		if i % 2 == 0 and i + 1 < _trail.size():
			_art.draw_line(_trail[i], _trail[i + 1], Color(1, 1, 1, 0.35), 2.0, true)
