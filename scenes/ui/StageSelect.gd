extends Control

## 스테이지 선택(UI 개편 2026-12-08, 설계 3절): 왼쪽 단원 목록 · 가운데 별자리 지도(칸 = 자전하는 대표 천체) · 오른쪽 정보 패널.
## 페이지 = PAGE_SIZE칸(T22): 단원 1은 한 페이지, 그 뒤는 두 단원(위 줄·아래 줄). 페이지 제목(_unit_label) = 걸친 단원과 칸 범위.
## 키보드: 방향키 이동(가장자리 칸에서 ←/→는 페이지 넘김), Q/E·PageUp/PageDown 페이지, Enter·Space 선택, Esc 메뉴.
## 마우스: 행성 클릭, 왼쪽 단원 클릭, 지도 양옆 화살표.

const CELL_SIZE := Vector2(116, 104)
const COLUMNS := 5
const PAGE_SIZE := 10
const ICON_PX := 34.0
const UNIT_NAMES := {1: "첫 궤도들", 2: "박자와 반사", 3: "얼음과 불", 4: "자기장의 들판", 5: "큰 하늘", 6: "별의 곁", 7: "하늘의 길", 8: "바람의 길", 9: "번개의 탑", 10: "자석별", 11: "비틀린 빛"}
## 단원별 별자리 모양(사람: "다 M 자라 별로" → 단원마다 다른 모양). 띠 안 비율 좌표, 스테이지 순서.
## 10칸 단원(단원 1)은 지도 전체, 5칸 단원은 페이지의 위 띠(앞 단원)·아래 띠(뒤 단원).
const UNIT_SHAPES := {
	1: [Vector2(0.06, 0.40), Vector2(0.25, 0.28), Vector2(0.45, 0.22), Vector2(0.66, 0.12), Vector2(0.90, 0.06),
		Vector2(0.08, 0.62), Vector2(0.27, 0.74), Vector2(0.45, 0.92), Vector2(0.67, 0.84), Vector2(0.90, 0.64)],
	2: [Vector2(0.06, 0.88), Vector2(0.27, 0.42), Vector2(0.50, 0.14), Vector2(0.73, 0.42), Vector2(0.94, 0.88)],
	3: [Vector2(0.06, 0.18), Vector2(0.26, 0.30), Vector2(0.46, 0.48), Vector2(0.64, 0.88), Vector2(0.92, 0.66)],
	4: [Vector2(0.10, 0.56), Vector2(0.30, 0.12), Vector2(0.56, 0.30), Vector2(0.62, 0.86), Vector2(0.90, 0.58)],
	5: [Vector2(0.06, 0.84), Vector2(0.30, 0.66), Vector2(0.50, 0.80), Vector2(0.72, 0.36), Vector2(0.94, 0.12)],
	6: [Vector2(0.08, 0.30), Vector2(0.30, 0.80), Vector2(0.50, 0.50), Vector2(0.70, 0.86), Vector2(0.92, 0.24)],
	7: [Vector2(0.06, 0.50), Vector2(0.28, 0.20), Vector2(0.50, 0.50), Vector2(0.72, 0.80), Vector2(0.94, 0.50)],
	# T73: 8 = 바람에 밀려 흐르는 완만한 띠(낮게 깔렸다 끝에서 들림), 9 = 번개 지그재그(위에서 아래로 꺾임).
	8: [Vector2(0.06, 0.62), Vector2(0.28, 0.72), Vector2(0.50, 0.66), Vector2(0.72, 0.44), Vector2(0.94, 0.30)],
	9: [Vector2(0.06, 0.06), Vector2(0.46, 0.28), Vector2(0.24, 0.64), Vector2(0.64, 0.92), Vector2(0.92, 0.62)],
	# T90: 10 = 자기력선 고리(솟았다가 오른쪽 끝에서 왼쪽 아래로 말려 돌아옴), 11 = 렌즈에 꺾인 빛(내려가다 가운데에서 크게 비껴 남).
	10: [Vector2(0.08, 0.72), Vector2(0.28, 0.18), Vector2(0.56, 0.10), Vector2(0.86, 0.40), Vector2(0.60, 0.90)],
	11: [Vector2(0.06, 0.14), Vector2(0.30, 0.30), Vector2(0.50, 0.86), Vector2(0.72, 0.56), Vector2(0.94, 0.72)],
}

var page := 0
var _cells: Array[Button] = []
var _planets: Array[SpinPlanet] = []
var _unit_label: Label
var _prev_btn: Button
var _next_btn: Button
var _map: Control
var _units_box: VBoxContainer
var _focus_i := -1
var _p_caps: Label
var _p_title: Label
var _p_unit: Label
var _p_stats: Label
var _p_go: Button
var _orbit_t := 0.0


func _ready() -> void:
	add_child(ObsBackdrop.new())

	# 위 띠.
	var top := Control.new()
	top.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	top.custom_minimum_size = Vector2(0, 60)
	add_child(top)
	var back := UiKit.button("← 메뉴", GameState.goto_menu, Vector2(96, 34))
	back.focus_mode = Control.FOCUS_NONE
	back.position = Vector2(28, 14)
	top.add_child(back)
	var title := UiKit.label("스테이지 선택", 17, UiKit.C_TEXT)
	title.position = Vector2(142, 19)
	top.add_child(title)
	var total := UiKit.mono_label("★ %d / %d" % [GameState.total_stars(), GameState.SLOT_COUNT], 14, UiKit.C_PEACH)
	top.add_child(total)
	total.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT, Control.PRESET_MODE_MINSIZE, 28)
	var rule := ColorRect.new()
	rule.color = UiKit.C_LINE
	rule.anchor_right = 1.0
	rule.offset_top = 60
	rule.offset_bottom = 61
	add_child(rule)

	# 왼쪽 단원 목록.
	_units_box = VBoxContainer.new()
	_units_box.position = Vector2(28, 92)
	_units_box.custom_minimum_size = Vector2(190, 0)
	_units_box.add_theme_constant_override("separation", 2)
	add_child(_units_box)

	# 가운데 지도.
	_unit_label = UiKit.mono_label("", 12, UiKit.C_MUTED)
	_unit_label.position = Vector2(270, 82)
	add_child(_unit_label)
	_map = Control.new()
	_map.position = Vector2(262, 110)
	_map.size = Vector2(580, 440)
	_map.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_map.draw.connect(_draw_map)
	add_child(_map)
	for i in GameState.SLOT_COUNT:
		var c := _make_cell(i)
		_map.add_child(c)
		_cells.append(c)
	_prev_btn = _page_button("‹", -1)
	_prev_btn.position = Vector2(232, 300)
	add_child(_prev_btn)
	_next_btn = _page_button("›", 1)
	_next_btn.position = Vector2(848, 300)
	add_child(_next_btn)

	# 오른쪽 정보 패널.
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UiKit.panel_box(18))
	panel.custom_minimum_size = Vector2(236, 0)
	add_child(panel)
	panel.anchor_left = 1.0
	panel.anchor_right = 1.0
	panel.offset_left = -264
	panel.offset_right = -28
	panel.offset_top = 92
	var pv := VBoxContainer.new()
	pv.add_theme_constant_override("separation", 6)
	panel.add_child(pv)
	_p_caps = UiKit.caps_label("STAGE", 11)
	pv.add_child(_p_caps)
	_p_title = UiKit.title_label("", 24)
	_p_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_p_title.custom_minimum_size.x = 200
	pv.add_child(_p_title)
	_p_unit = UiKit.label("", 13, UiKit.C_MUTED)
	pv.add_child(_p_unit)
	var sp := Control.new()
	sp.custom_minimum_size = Vector2(0, 8)
	pv.add_child(sp)
	_p_stats = UiKit.mono_label("", 12, UiKit.C_MUTED)
	pv.add_child(_p_stats)
	var sp2 := Control.new()
	sp2.custom_minimum_size = Vector2(0, 10)
	pv.add_child(sp2)
	_p_go = UiKit.button("출발  ▸", _go_focused, Vector2(200, 40), true)
	_p_go.focus_mode = Control.FOCUS_NONE
	pv.add_child(_p_go)

	var hint := UiKit.mono_label("←→↑↓ 스테이지    Q / E 단원    Enter 시작    Esc 메뉴", 12, UiKit.C_MUTED)
	add_child(hint)
	hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 24)
	hint.position.x = 28

	get_viewport().gui_focus_changed.connect(_on_focus)
	_focus_default()


func _process(delta: float) -> void:
	_orbit_t += delta
	_map.queue_redraw()


func _page_of(i: int) -> int:
	return floori(i / float(PAGE_SIZE))


func page_count() -> int:
	return ceili(float(GameState.SLOT_COUNT) / PAGE_SIZE)


## 가장자리 칸의 ←/→는 포커스 이동 대신 페이지를 넘긴다(포커스 이동보다 먼저 받아야 해서 _input).
func _input(event: InputEvent) -> void:
	var f := get_viewport().gui_get_focus_owner()
	var i := _cells.find(f)
	if i < 0:
		return
	var col := (i % PAGE_SIZE) % COLUMNS
	if event.is_action_pressed("ui_left") and col == 0 and page > 0:
		get_viewport().set_input_as_handled()
		set_page(page - 1, i - PAGE_SIZE + COLUMNS - 1)
	elif event.is_action_pressed("ui_right") and col == COLUMNS - 1 and page < page_count() - 1:
		get_viewport().set_input_as_handled()
		set_page(page + 1, i + PAGE_SIZE - COLUMNS + 1)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		GameState.goto_menu()
	elif event is InputEventKey and event.pressed and not event.echo:
		var k := (event as InputEventKey).keycode
		if k == KEY_Q or k == KEY_PAGEUP:
			get_viewport().set_input_as_handled()
			_turn(-1)
		elif k == KEY_E or k == KEY_PAGEDOWN:
			get_viewport().set_input_as_handled()
			_turn(1)


func _turn(d: int) -> void:
	var p := clampi(page + d, 0, page_count() - 1)
	if p == page:
		return
	var f := _cells.find(get_viewport().gui_get_focus_owner())
	set_page(p, f + (p - page) * PAGE_SIZE if f >= 0 else -1)


## 페이지를 바꾸고 칸 focus_idx(전체 번호)에 포커스. -1이면 그 페이지의 기본 칸.
func set_page(p: int, focus_idx := -1) -> void:
	page = p
	for i in _cells.size():
		_cells[i].visible = _page_of(i) == page
	_unit_label.text = _unit_text(page)
	_arrow_state(_prev_btn, page > 0)
	_arrow_state(_next_btn, page < page_count() - 1)
	_build_units()
	if focus_idx < 0 or focus_idx >= _cells.size() or _page_of(focus_idx) != page:
		focus_idx = _default_cell(page)
	_cells[focus_idx].grab_focus()


## 페이지 제목: 그 페이지에 걸친 단원과 칸 범위. 예) "단원 2 · 11–15      단원 3 · 16–20"
func _unit_text(p: int) -> String:
	var a := p * PAGE_SIZE + 1
	var b := mini(a + PAGE_SIZE - 1, GameState.SLOT_COUNT)
	var parts: PackedStringArray = []
	for u in GameState.UNITS:
		var lo := maxi(int(u.first), a)
		var hi := mini(int(u.last), b)
		if lo <= hi:
			parts.append("단원 %d  ·  %d–%d" % [u.unit, lo, hi])
	return "      ".join(parts)


## 왼쪽 단원 목록: 번호 · 이름 · 클리어 수. 지금 페이지에 걸친 단원 = 페리윙클 막대. 누르면 그 단원 페이지로.
func _build_units() -> void:
	for c in _units_box.get_children():
		c.queue_free()
	_units_box.add_child(UiKit.caps_label("UNITS", 10))
	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 6)
	_units_box.add_child(gap)
	var a := page * PAGE_SIZE + 1
	var b := mini(a + PAGE_SIZE - 1, GameState.SLOT_COUNT)
	for u in GameState.UNITS:
		var lo := int(u.first)
		var hi := int(u.last)
		var cleared := 0
		for s in range(lo, hi + 1):
			if GameState.is_cleared(GameState.slot_id(s - 1)):
				cleared += 1
		var on := lo <= b and hi >= a
		var btn := Button.new()
		btn.focus_mode = Control.FOCUS_NONE
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		btn.custom_minimum_size = Vector2(190, 32)
		btn.text = "%02d   %s" % [u.unit, UNIT_NAMES.get(u.unit, "")]
		btn.add_theme_font_override("font", UiKit.sans())
		btn.add_theme_font_size_override("font_size", 13)
		btn.add_theme_color_override("font_color", UiKit.C_TEXT if on else UiKit.C_MUTED)
		btn.add_theme_color_override("font_hover_color", UiKit.C_PERI)
		var st := StyleBoxFlat.new()
		st.bg_color = Color(UiKit.C_PERI, 0.08 if on else 0.0)
		st.border_color = UiKit.C_PERI
		st.border_width_left = 2 if on else 0
		st.content_margin_left = 10
		for k in ["normal", "hover", "pressed", "focus"]:
			btn.add_theme_stylebox_override(k, st)
		var n := UiKit.mono_label("%d/%d" % [cleared, hi - lo + 1], 11, UiKit.C_PERI if on else UiKit.C_DIM)
		n.mouse_filter = Control.MOUSE_FILTER_IGNORE
		n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		n.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		n.anchor_left = 1.0
		n.anchor_right = 1.0
		n.anchor_bottom = 1.0
		n.offset_left = -60
		n.offset_right = -10
		btn.add_child(n)
		btn.pressed.connect(func() -> void: set_page(_page_of(lo - 1), lo - 1))
		_units_box.add_child(btn)


## 화살표는 숨기지 않고 흐리게 한다.
func _arrow_state(b: Button, on: bool) -> void:
	b.disabled = not on
	b.modulate.a = 1.0 if on else 0.0
	b.mouse_filter = Control.MOUSE_FILTER_STOP if on else Control.MOUSE_FILTER_IGNORE


func _page_button(text: String, d: int) -> Button:
	var b := UiKit.button(text, _turn.bind(d), Vector2(28, 64))
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 22)
	return b


## 처음 페이지 = 진행도로 열린 칸(첫 칸 또는 앞 칸 클리어) 중 가장 뒤 칸의 페이지(Stage 10 클리어 → 2페이지).
## dev_unlock_all은 보지 않는다(모든 칸이 열려 늘 "준비 중"뿐인 마지막 페이지로 열리기 때문, T41).
func _focus_default() -> void:
	var last := 0
	for i in range(1, GameState.SLOT_COUNT):
		if GameState.is_cleared(GameState.slot_id(i - 1)):
			last = i
	set_page(_page_of(last), last)


## 페이지의 기본 칸: 그 페이지 마지막 플레이 가능 칸, 없으면 첫 칸.
func _default_cell(p: int) -> int:
	var pick := p * PAGE_SIZE
	for i in range(p * PAGE_SIZE, mini((p + 1) * PAGE_SIZE, _cells.size())):
		if not _cells[i].disabled:
			pick = i
	return pick


func _cell_center(i: int) -> Vector2:
	var u := GameState.unit_of(i)
	var first := 1
	var last := 1
	for d in GameState.UNITS:
		if int(d.unit) == u:
			first = int(d.first)
			last = int(d.last)
	var k := i - (first - 1)
	var shape: Array = UNIT_SHAPES.get(u, UNIT_SHAPES[7])
	var s: Vector2 = shape[k % shape.size()]
	var band := Vector2(0.04, 0.96)
	if last - first + 1 <= PAGE_SIZE / 2:
		band = Vector2(0.04, 0.42) if (first - 1) % PAGE_SIZE == 0 else Vector2(0.58, 0.96)
	return _map.size * Vector2(s.x, lerpf(band.x, band.y, s.y))


## 칸 = 투명 버튼(행성 + 번호 + 이름). 포커스 표시는 지도(_draw_map)가 궤도 고리·위성으로 그린다.
func _make_cell(i: int) -> Button:
	var id := GameState.slot_id(i)
	var unlocked := GameState.is_slot_unlocked(i)
	var idx := GameState.stage_index(id)
	var built := idx >= 0
	var playable := unlocked and built

	var b := Button.new()
	b.custom_minimum_size = CELL_SIZE
	b.size = CELL_SIZE
	b.position = _cell_center(i) - Vector2(CELL_SIZE.x * 0.5, ICON_PX * 0.5 + 10)
	var empty := StyleBoxEmpty.new()
	for k in ["normal", "hover", "pressed", "focus", "disabled"]:
		b.add_theme_stylebox_override(k, empty)
	b.disabled = not playable
	b.focus_mode = Control.FOCUS_ALL
	if playable:
		b.pressed.connect(GameState.goto_stage.bind(id))
		b.mouse_entered.connect(b.grab_focus)

	var kind := "rocky"
	if built:
		kind = str(GameState.STAGES[idx].get("icon", "rocky"))
	var pl := SpinPlanet.new(kind, ICON_PX, float(i))
	pl.position = Vector2((CELL_SIZE.x - ICON_PX) * 0.5, 10)
	if not playable:
		pl.set_spin(0.0)
		pl.set_alpha(0.28)
	b.add_child(pl)
	_planets.append(pl)

	var num := UiKit.mono_label("%d" % (i + 1), 12, UiKit.C_MUTED if playable else UiKit.C_DIM, true)
	num.position = Vector2(0, ICON_PX + 18)
	num.size.x = CELL_SIZE.x
	num.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(num)
	var nm := UiKit.label(GameState.SLOT_NAMES[i] if built else "준비 중", 12, UiKit.C_MUTED if playable else UiKit.C_DIM, true)
	nm.position = Vector2(0, ICON_PX + 34)
	nm.size.x = CELL_SIZE.x
	nm.clip_text = true
	nm.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(nm)
	if built and GameState.has_star(id):
		var st := UiKit.label("★", 12, UiKit.C_PEACH)
		st.position = Vector2(CELL_SIZE.x * 0.5 + ICON_PX * 0.5 - 2, 2)
		st.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(st)
	b.set_meta("labels", [num, nm])

	# 키 이동: 같은 페이지 안 좌우 = 앞뒤 칸, 위아래 = 줄 바꿈(가장자리 좌우는 _input이 페이지를 넘긴다).
	var base := _page_of(i) * PAGE_SIZE
	var k := i - base
	b.set_meta("nb", [base + clampi(k - 1, 0, 9), base + clampi(k + 1, 0, 9), base + (k - 5 if k >= 5 else k), base + (k + 5 if k < 5 else k)])
	return b


func _on_focus(c: Control) -> void:
	var i := _cells.find(c)
	if i < 0:
		return
	var prev := _focus_i
	_focus_i = i
	if prev >= 0 and prev < _cells.size():
		_style_cell(prev, false)
	_style_cell(i, true)
	_update_panel(i)


func _style_cell(i: int, on: bool) -> void:
	var b := _cells[i]
	var nb: Array = b.get_meta("nb")
	if on:
		b.focus_neighbor_left = b.get_path_to(_cells[mini(nb[0], _cells.size() - 1)])
		b.focus_neighbor_right = b.get_path_to(_cells[mini(nb[1], _cells.size() - 1)])
		b.focus_neighbor_top = b.get_path_to(_cells[mini(nb[2], _cells.size() - 1)])
		b.focus_neighbor_bottom = b.get_path_to(_cells[mini(nb[3], _cells.size() - 1)])
	var labels: Array = b.get_meta("labels")
	if not b.disabled:
		(labels[0] as Label).add_theme_color_override("font_color", UiKit.C_PERI if on else UiKit.C_MUTED)
		(labels[1] as Label).add_theme_color_override("font_color", UiKit.C_TEXT if on else UiKit.C_MUTED)
		_planets[i].set_spin(0.55 if on else 0.18)


func _update_panel(i: int) -> void:
	var id := GameState.slot_id(i)
	var built := GameState.stage_index(id) >= 0
	var unit := GameState.unit_of(i)
	_p_caps.text = "STAGE %d" % (i + 1)
	_p_title.text = GameState.SLOT_NAMES[i] if built else "준비 중"
	_p_unit.text = "단원 %d · %s" % [unit, UNIT_NAMES.get(unit, "")]
	if not built:
		_p_stats.text = "아직 만들지 않은 칸"
	elif not GameState.is_slot_unlocked(i):
		_p_stats.text = "앞 스테이지를 깨면 열림"
	else:
		var best := GameState.get_best_fuel(id)
		_p_stats.text = "별            %s\n최고 남은 연료  %s\n시도            %d" % [
			"★ 획득" if GameState.has_star(id) else "☆ 미획득",
			("%d%%" % roundi(best * 100.0)) if GameState.is_cleared(id) else "—",
			int(GameState.get_stat(id, "attempts"))]
	_p_go.disabled = _cells[i].disabled


func _go_focused() -> void:
	if _focus_i >= 0 and not _cells[_focus_i].disabled:
		GameState.goto_stage(GameState.slot_id(_focus_i))


## 지도: 칸 사이 선(같은 단원끼리, 깬 구간 = 페리윙클, 아니면 점선) + 지금 칸 궤도 고리·위성.
func _draw_map() -> void:
	var a := page * PAGE_SIZE
	var b := mini(a + PAGE_SIZE, _cells.size())
	var ic := Vector2.ZERO
	for i in range(a, b - 1):
		if GameState.unit_of(i) != GameState.unit_of(i + 1):
			continue
		var p := _cell_center(i) + ic
		var q := _cell_center(i + 1) + ic
		if GameState.is_cleared(GameState.slot_id(i)):
			_map.draw_line(p, q, Color(UiKit.C_PERI, 0.4), 1.0, true)
		else:
			_map.draw_dashed_line(p, q, UiKit.C_DIM, 1.0, 4.0, true)
	if _focus_i >= a and _focus_i < b:
		var c := _cell_center(_focus_i) + ic
		_map.draw_arc(c, 30.0, 0, TAU, 64, Color(UiKit.C_PERI, 0.55), 1.0, true)
		_map.draw_arc(c, 40.0, 0, TAU, 64, Color(UiKit.C_PERI, 0.15), 1.0, true)
		var ang := _orbit_t * 1.3
		_map.draw_circle(c + Vector2(cos(ang), sin(ang)) * 30.0, 3.0, UiKit.C_TEXT)
