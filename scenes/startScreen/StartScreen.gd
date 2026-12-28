extends Control

## 홈(손글씨 UI 2026-12-28): 왼쪽 = GRAVITA + 소개 + 세로 메뉴(고른 줄 = 피치 + 우주선).
## 오른쪽 = "기믹 모음"(사람 2026-12-13, 시안 B 채택): 게임 별 바탕 위에 게임 안 그림(SVG)들이 둥둥 떠서 각자 제 동작만 조금씩.
## 옛 관측도(격자·동심원·궤적선)는 뺐다. 그림 자리는 1152×648 기준 좌표, 창 크기에 맞춰 _layout이 비율로 옮긴다.

const STARFIELD := preload("res://materials/starfield_bg.tres")
const BASE := Vector2(1152, 648)

var start_button: Button
var quit_button: Button
var _art: Node2D
var _t := 0.0
## [node, base_pos, bob_amp, bob_speed, phase, spin]
var _floaters: Array = []
var _flame: Sprite2D
var _moon: Node2D
var _star: Sprite2D
## [node, start_pos, velocity, phase]
var _sats: Array = []


func _ready() -> void:
	var sky := ColorRect.new()
	sky.material = STARFIELD
	sky.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sky.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(sky)
	# 왼쪽 글자가 별 바탕 위에서도 읽히게 옅은 그늘.
	var shade := TextureRect.new()
	var g := Gradient.new()
	g.set_color(0, Color(0.03, 0.03, 0.07, 0.75))
	g.set_color(1, Color(0.03, 0.03, 0.07, 0.0))
	var gt := GradientTexture2D.new()
	gt.gradient = g
	gt.fill_to = Vector2(1, 0)
	shade.texture = gt
	shade.stretch_mode = TextureRect.STRETCH_SCALE
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	shade.anchor_bottom = 1.0
	shade.offset_right = 560
	add_child(shade)
	_art = Node2D.new()
	add_child(_art)
	_build_art()

	var left := VBoxContainer.new()
	left.position = Vector2(72, 52)  # 메뉴 여섯 줄이 아래 기록 줄과 안 붙게
	left.add_theme_constant_override("separation", 0)
	add_child(left)
	var logo := UiKit.wordmark(64)
	left.add_child(logo)
	left.add_child(UiKit.label(tr("UI_TAGLINE"), 16, UiKit.C_MUTED))
	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 22)
	left.add_child(gap)

	var cont := _continue_index()
	start_button = _menu_item(tr("UI_CONTINUE"), "%d · %s" % [cont + 1, tr(GameState.SLOT_NAMES[cont])], _on_continue.bind(cont))
	left.add_child(start_button)
	left.add_child(_menu_item(tr("UI_STAGE_SELECT"), "", GameState.goto_stage_select))
	left.add_child(_menu_item(tr("UI_COLLECTION"), "" if GameState.new_unlocks().is_empty() else tr("UI_UNLOCKED") % ", ".join(GameState.new_unlocks()),
		GameState.goto_rescue_book if GameState.new_unlocks().is_empty() else GameState.goto_ship_dress))
	left.add_child(_menu_item(tr("UI_SETTINGS"), "", GameState.goto_settings))
	left.add_child(_menu_item(tr("UI_LICENSES_TITLE"), "", GameState.goto_licenses))
	quit_button = _menu_item(tr("UI_QUIT"), "", _on_quit_pressed)
	left.add_child(quit_button)

	var foot := UiKit.label("%s   ·   %s" % [GameState.star_text(), tr("UI_TOTAL_TIME") % _play_time()], 12, UiKit.C_MUTED)
	add_child(foot)
	foot.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 20)
	foot.position.x = 72
	var keys := UiKit.label(tr("UI_MENU_KEYS"), 12, UiKit.C_MUTED)
	add_child(keys)
	keys.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, 20)

	Audio.grab_quietly(start_button)
	resized.connect(_layout)
	_layout()


## 그림 묶음을 창 크기에 맞춘다(1152×648에서 그대로, 다른 크기면 비율 유지·오른쪽 아래 기준).
func _layout() -> void:
	if size.x <= 0.0 or size.y <= 0.0:
		return
	var k := minf(size.x / BASE.x, size.y / BASE.y)
	_art.scale = Vector2.ONE * k
	_art.position = size - BASE * k


func _sprite(path: String, px: float, pos: Vector2) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = load(path)
	s.scale = Vector2.ONE * (px / float(s.texture.get_width()))
	s.position = pos
	_art.add_child(s)
	return s


func _float(n: Node2D, amp: float, speed: float, phase: float, spin := 0.0) -> void:
	_floaters.append([n, n.position, amp, speed, phase, spin])


func _build_art() -> void:
	var bh := _sprite("res://assets/svg/space/blackhole.svg", 150, Vector2(930, 190))
	_float(bh, 3.0, 0.3, 0.2)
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
	_star = _sprite("res://assets/svg/space/star_pickup.svg", 38, Vector2(890, 330))
	_float(_star, 6.0, 0.9, 0.0)
	# 가스 행성을 도는 달(뒤로 갈 때는 행성 뒤).
	_moon = _sprite("res://assets/svg/space/moon.svg", 30, Vector2(760, 420))
	var sat := _sprite("res://assets/svg/space/sat_telescope.svg", 40, Vector2(600, 520))
	_sats.append([sat, Vector2(600, 520), Vector2(10, -4), 0.0])
	var ship := Node2D.new()
	_flame = Sprite2D.new()
	_flame.texture = load("res://assets/svg/ship/flame.svg")
	_flame.position = Vector2(-31, 0) * 1.1
	_flame.scale = Vector2.ONE * 0.66
	ship.add_child(_flame)
	var body := Sprite2D.new()
	body.texture = load("res://assets/svg/ship/ship.svg")
	body.scale = Vector2.ONE * 0.66
	ship.add_child(body)
	_art.add_child(ship)
	ship.position = Vector2(640, 220)
	ship.rotation = -0.5
	_float(ship, 7.0, 0.55, 1.7)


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
	var mang := _t * 0.6
	_moon.position = Vector2(760, 420) + Vector2(cos(mang) * 130.0, sin(mang) * 38.0).rotated(0.25)
	_moon.z_index = 1 if sin(mang) > 0.0 else -1
	_flame.scale.x = 0.66 * (0.75 + 0.3 * sin(_t * 37.0))
	_flame.modulate.a = 0.6 + 0.4 * absf(sin(_t * 1.3))
	_star.scale = Vector2.ONE * (38.0 / float(_star.texture.get_width())) * (1.0 + 0.1 * sin(_t * 3.0))


## 세로 메뉴 항목: 글자만, 포커스 = 피치 글자 + 앞에 우주선. sub = 글자 바로 뒤 작은 글자(멀리 두면 배경 그림과 겹친다 — 사람 2026-12-28).
func _menu_item(text: String, sub: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.custom_minimum_size = Vector2(410, 52)
	b.add_theme_font_override("font", UiKit.hand_font())
	b.add_theme_font_size_override("font_size", UiKit.hand_size(22))
	b.add_theme_color_override("font_color", UiKit.C_TEXT)
	for st in ["font_focus_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(st, UiKit.C_SEL)
	var flat := StyleBoxEmpty.new()
	for st in ["normal", "focus", "hover", "pressed"]:
		b.add_theme_stylebox_override(st, flat)
	var ship := UiKit.icon(load("res://assets/svg/ship/ship.svg"), 46)
	b.add_child(ship)
	ship.position = Vector2(0, 3)
	ship.size = Vector2(46, 46)
	ship.visible = false
	var s: Label = null
	var sub_x := UiKit.hand_font().get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, UiKit.hand_size(22)).x + 24.0
	if sub != "":
		s = UiKit.label(sub, 14, UiKit.C_MUTED)
		s.mouse_filter = Control.MOUSE_FILTER_IGNORE
		s.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		b.add_child(s)
		s.position = Vector2(sub_x, 0)
		s.size.y = b.custom_minimum_size.y
	var shift := func(on: bool) -> void:
		ship.visible = on
		flat.content_margin_left = 58 if on else 0
		if s != null:
			s.position.x = sub_x + (58.0 if on else 0.0)
	b.focus_entered.connect(shift.bind(true))
	b.focus_exited.connect(shift.bind(false))
	b.pressed.connect(cb)
	b.mouse_entered.connect(b.grab_focus)
	return b


## 이어하기 = 안 깬 첫 칸(다 깼으면 마지막으로 만든 칸 — 빈 칸은 열 수 없다, T57). 만들어진 스테이지만.
func _continue_index() -> int:
	for i in GameState.SLOT_COUNT:
		var id := GameState.slot_id(i)
		if GameState.stage_index(id) >= 0 and not GameState.is_cleared(id):
			return i
	return GameState.slot_of(GameState.STAGES[-1].id)


func _on_continue(i: int) -> void:
	GameState.goto_stage(GameState.slot_id(i))


func _play_time() -> String:
	var s := 0.0
	for i in GameState.SLOT_COUNT:
		s += GameState.get_stat(GameState.slot_id(i), "play_seconds")
	var m := int(s / 60.0)
	return "%dh %02dm" % [m / 60, m % 60]


func _on_quit_pressed() -> void:
	get_tree().quit()
