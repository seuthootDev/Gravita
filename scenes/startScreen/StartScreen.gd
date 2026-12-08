extends Control

## 홈(UI 개편 2026-12-08, 설계 2절): 왼쪽 = 라벨 + GRAVITA + 소개 + 세로 메뉴(이어하기·스테이지 선택·종료),
## 오른쪽 = 궤도 관측도(좌표 격자·동심원·축 + 자전 행성 + 페리윙클 궤적 위를 가는 우주선 + 피치 GOAL).

const SHIP := preload("res://scenes/objects/ship/Ship_BoosterOn.tscn")
## 관측도 중심(화면 비율)과 궤적 베지어 조절점(중심 기준 px).
const CENTER := Vector2(0.71, 0.5)
const PATH_PTS := [Vector2(-300, 170), Vector2(-190, 120), Vector2(-120, -110), Vector2(25, -118),
	Vector2(170, -126), Vector2(200, -40), Vector2(262, -215)]

var start_button: Button
var quit_button: Button
var _orbit: Control
var _ship: Node2D
var _curve := Curve2D.new()


func _ready() -> void:
	var bg := ObsBackdrop.new()
	bg.rings_center = CENTER
	bg.rings = PackedFloat32Array([96.0, 168.0, 250.0])
	bg.axes = true
	add_child(bg)

	_orbit = Control.new()
	_orbit.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_orbit.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_orbit.draw.connect(_draw_orbit)
	add_child(_orbit)
	var planet := SpinPlanet.new("ringed", 84.0, 3.0)
	planet.set_spin(0.08)
	_orbit.add_child(planet)
	_ship = SHIP.instantiate()
	_ship.scale = Vector2(0.55, 0.55)
	_orbit.add_child(_ship)
	for i in range(0, PATH_PTS.size() - 1, 3):
		var a: Vector2 = PATH_PTS[i]
		var c1: Vector2 = PATH_PTS[i + 1]
		var c2: Vector2 = PATH_PTS[i + 2]
		var b: Vector2 = PATH_PTS[i + 3]
		if i == 0:
			_curve.add_point(a, Vector2.ZERO, c1 - a)
		else:
			_curve.set_point_out(_curve.point_count - 1, c1 - a)
		_curve.add_point(b, c2 - b, Vector2.ZERO)

	var left := VBoxContainer.new()
	left.position = Vector2(72, 150)
	left.add_theme_constant_override("separation", 6)
	add_child(left)
	left.add_child(UiKit.caps_label("GRAVITY NAVIGATION OBSERVATORY", 11))
	var logo := UiKit.title_label("G R A V I T A", 64)
	left.add_child(logo)
	left.add_child(UiKit.label("중력을 빌려 날아가는 궤도 퍼즐", 16, UiKit.C_MUTED))
	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 40)
	left.add_child(gap)

	var cont := _continue_index()
	start_button = _menu_item("이어하기", "%d · %s" % [cont + 1, GameState.SLOT_NAMES[cont]], _on_continue.bind(cont))
	left.add_child(start_button)
	left.add_child(_menu_item("스테이지 선택", "", GameState.goto_stage_select))
	quit_button = _menu_item("종료", "", _on_quit_pressed)
	left.add_child(quit_button)

	var foot := UiKit.mono_label("★ %d / %d   ·   기록 시간 %s" % [GameState.total_stars(), GameState.SLOT_COUNT, _play_time()], 12, UiKit.C_MUTED)
	add_child(foot)
	foot.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 28)
	foot.position.x = 72
	var keys := UiKit.mono_label("↑↓ 선택    Enter 확인", 12, UiKit.C_MUTED)
	add_child(keys)
	keys.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, 28)

	start_button.grab_focus()
	resized.connect(_layout)
	_layout()


func _layout() -> void:
	var c := size * CENTER
	var p: SpinPlanet = _orbit.get_child(0)
	p.position = c - p.size * 0.5
	_orbit.queue_redraw()


func _process(_delta: float) -> void:
	if _curve.point_count < 2:
		return
	var L := _curve.get_baked_length()
	var t := fmod(Time.get_ticks_msec() * 0.00006, 1.0)
	var d := t * L
	var c := size * CENTER
	var pos := _curve.sample_baked(d)
	var ahead := _curve.sample_baked(minf(d + 4.0, L))
	_ship.position = c + pos
	_ship.rotation = (ahead - pos).angle()
	_ship.modulate.a = clampf(minf(t, 1.0 - t) * 12.0, 0.0, 1.0)


func _draw_orbit() -> void:
	var c := size * CENTER
	var pts := _curve.get_baked_points()
	var shifted := PackedVector2Array()
	for q in pts:
		shifted.append(c + q)
	if shifted.size() > 1:
		_orbit.draw_polyline(shifted, Color(UiKit.C_PERI, 0.10), 7.0, true)
		_orbit.draw_polyline(shifted, Color(UiKit.C_PERI, 0.85), 1.5, true)
	var g: Vector2 = c + PATH_PTS[PATH_PTS.size() - 1]
	_orbit.draw_arc(g, 9.0, 0, TAU, 32, UiKit.C_PEACH, 1.5, true)
	_orbit.draw_circle(g, 2.5, UiKit.C_PEACH)
	_orbit.draw_string(UiKit.mono(), g + Vector2(15, 4), "GOAL", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, UiKit.C_PEACH)
	# 각도 눈금.
	var tick := Color(1, 1, 1, 0.25)
	_orbit.draw_line(c + Vector2(250, -5), c + Vector2(250, 5), tick)
	_orbit.draw_string(UiKit.mono(), c + Vector2(254, -8), "0°", HORIZONTAL_ALIGNMENT_LEFT, -1, 10, UiKit.C_DIM)
	_orbit.draw_line(c + Vector2(-5, -250), c + Vector2(5, -250), tick)
	_orbit.draw_string(UiKit.mono(), c + Vector2(8, -252), "90°", HORIZONTAL_ALIGNMENT_LEFT, -1, 10, UiKit.C_DIM)


## 세로 메뉴 항목: 글자만, 포커스 = 왼쪽 페리윙클 막대 + 옅은 바탕. sub = 오른쪽 작은 고정폭 글자.
func _menu_item(text: String, sub: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.custom_minimum_size = Vector2(320, 46)
	b.add_theme_font_override("font", UiKit.sans())
	b.add_theme_font_size_override("font_size", 19)
	b.add_theme_color_override("font_color", UiKit.C_MUTED)
	for st in ["font_focus_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(st, UiKit.C_TEXT)
	var off := StyleBoxEmpty.new()
	off.content_margin_left = 18
	var on := StyleBoxFlat.new()
	on.bg_color = Color(UiKit.C_PERI, 0.08)
	on.border_color = UiKit.C_PERI
	on.border_width_left = 2
	on.content_margin_left = 18
	b.add_theme_stylebox_override("normal", off)
	for st in ["focus", "hover", "pressed"]:
		b.add_theme_stylebox_override(st, on)
	b.pressed.connect(cb)
	b.mouse_entered.connect(b.grab_focus)
	if sub != "":
		var s := UiKit.mono_label(sub, 12, UiKit.C_PERI)
		s.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT, Control.PRESET_MODE_MINSIZE, 14)
		s.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(s)
	return b


## 이어하기 = 안 깬 첫 칸(다 깼으면 마지막으로 만든 칸 — 빈 칸은 열 수 없다, T57). 만들어진 스테이지만.
func _continue_index() -> int:
	for i in GameState.SLOT_COUNT:
		var id := GameState.slot_id(i)
		if GameState.stage_index(id) >= 0 and not GameState.is_cleared(id):
			return i
	return GameState.stage_index(GameState.STAGES[-1].id)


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
