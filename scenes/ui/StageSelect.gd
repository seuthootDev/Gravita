extends Control

## 스테이지 선택: GameState.SLOT_COUNT칸을 PAGE_SIZE칸씩 페이지로 나눈다(T22). 한 줄에 COLUMNS칸.
## 칸 상태 = 잠김 / 준비 중(해금됐지만 미제작) / 플레이 가능(별 1개 + 클리어 표시). 페이지 제목 = 단원(GameState.UNITS).
## 키보드: 방향키 이동(가장자리 칸에서 ←/→는 페이지 넘김), Q/E·PageUp/PageDown 페이지, Enter·Space 선택, Esc 메뉴.
## 마우스: 칸 클릭, 그리드 양옆 화살표 버튼.

const CELL_SIZE := Vector2(168, 150)
const COLUMNS := 5
const PAGE_SIZE := 10

var page := 0
var _cells: Array[Button] = []
var _unit_label: Label
var _prev_btn: Button
var _next_btn: Button


func _ready() -> void:
	var root := VBoxContainer.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.alignment = BoxContainer.ALIGNMENT_CENTER
	root.add_theme_constant_override("separation", 18)
	add_child(root)

	root.add_child(UiKit.label("스테이지 선택", 38, UiKit.C_HULL, true))

	var total := HBoxContainer.new()
	total.alignment = BoxContainer.ALIGNMENT_CENTER
	total.add_theme_constant_override("separation", 8)
	total.add_child(UiKit.icon(UiKit.TEX_STAR_ON, 26))
	total.add_child(UiKit.label("%d / %d" % [GameState.total_stars(), GameState.SLOT_COUNT], 20, UiKit.C_HULL))
	root.add_child(total)

	_unit_label = UiKit.label("", 18, UiKit.C_ACCENT, true)
	root.add_child(_unit_label)

	var mid := HBoxContainer.new()
	mid.alignment = BoxContainer.ALIGNMENT_CENTER
	mid.add_theme_constant_override("separation", 20)
	root.add_child(mid)
	_prev_btn = _page_button("←", -1)
	mid.add_child(_prev_btn)
	var grid := GridContainer.new()
	grid.columns = COLUMNS
	grid.add_theme_constant_override("h_separation", 16)
	grid.add_theme_constant_override("v_separation", 16)
	mid.add_child(grid)
	for i in GameState.SLOT_COUNT:
		var c := _make_cell(i)
		grid.add_child(c)
		_cells.append(c)
	_next_btn = _page_button("→", 1)
	mid.add_child(_next_btn)

	var back := UiKit.button("← 메뉴", GameState.goto_menu, Vector2(120, 40))
	back.focus_mode = Control.FOCUS_NONE
	add_child(back)
	back.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_KEEP_SIZE, 24)

	var hint := UiKit.label("방향키  선택   ·   Q / E  페이지   ·   Enter 시작   ·   Esc 메뉴", 15, Color(UiKit.C_HULL, 0.6))
	add_child(hint)
	hint.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 30)

	_focus_default()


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


## 화살표는 숨기지 않고 흐리게 한다(숨기면 그리드가 옆으로 밀린다).
func _arrow_state(b: Button, on: bool) -> void:
	b.disabled = not on
	b.modulate.a = 1.0 if on else 0.0
	b.mouse_filter = Control.MOUSE_FILTER_STOP if on else Control.MOUSE_FILTER_IGNORE


func _page_button(text: String, d: int) -> Button:
	var b := UiKit.button(text, _turn.bind(d), Vector2(56, 96))
	b.focus_mode = Control.FOCUS_NONE
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.add_theme_font_size_override("font_size", 28)
	return b


## 처음 페이지 = 진행도로 열린 칸(첫 칸 또는 앞 칸 클리어) 중 가장 뒤 칸의 페이지(Stage 10 클리어 → 2페이지).
## dev_unlock_all은 보지 않는다(모든 칸이 열려 늘 "준비 중"뿐인 마지막 페이지로 열리기 때문, T41).
func _focus_default() -> void:
	var last := 0
	for i in range(1, GameState.SLOT_COUNT):
		if GameState.is_cleared(GameState.slot_id(i - 1)):
			last = i
	set_page(_page_of(last))


## 페이지의 기본 칸: 그 페이지 마지막 플레이 가능 칸, 없으면 첫 칸.
func _default_cell(p: int) -> int:
	var pick := p * PAGE_SIZE
	for i in range(p * PAGE_SIZE, mini((p + 1) * PAGE_SIZE, _cells.size())):
		if not _cells[i].disabled:
			pick = i
	return pick


func _make_cell(i: int) -> Button:
	var id := GameState.slot_id(i)
	var unlocked := GameState.is_slot_unlocked(i)
	var built := GameState.stage_index(id) >= 0
	var playable := unlocked and built

	var b := Button.new()
	b.custom_minimum_size = CELL_SIZE
	UiKit.style_button(b)
	b.disabled = not playable
	b.focus_mode = Control.FOCUS_ALL
	# 잠긴·준비 중 칸도 키보드 포커스를 받는다(포커스 배경이 밝으니 글자를 어둡게 바꾼다, T22).
	b.focus_entered.connect(_set_text_focus.bind(b, true))
	b.focus_exited.connect(_set_text_focus.bind(b, false))
	if playable:
		b.pressed.connect(GameState.goto_stage.bind(id))
		b.mouse_entered.connect(b.grab_focus)

	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 6)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(v)

	var dim := 1.0 if playable else 0.45
	v.add_child(_cell_label(str(i + 1), 40, Color(UiKit.C_HULL, dim)))
	v.add_child(_cell_label(GameState.SLOT_NAMES[i], 16, Color(UiKit.C_HULL, dim)))
	if not unlocked:
		var lock := UiKit.icon(UiKit.TEX_LOCK, 30)
		lock.modulate = Color(1, 1, 1, 0.75)
		v.add_child(lock)
	elif not built:
		v.add_child(_cell_label("준비 중", 15, Color(UiKit.C_ACCENT, 0.7)))
	else:
		v.add_child(_status_row(id))
	return b


## 플레이 가능 칸의 아랫줄: 별 1개(얻음/못 얻음) + 클리어했으면 "CLEAR".
func _status_row(id: String) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 8)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(UiKit.star_icon(GameState.has_star(id), 28))
	if GameState.is_cleared(id):
		var l := UiKit.label("CLEAR", 14, UiKit.C_GOAL)
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(l)
	return row


func _cell_label(text: String, font_size: int, color: Color) -> Label:
	var l := UiKit.label(text, font_size, color, true)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.custom_minimum_size.x = CELL_SIZE.x - 16
	return l


## 포커스(하이라이트 = 밝은 accent 배경)일 때 칸 안 글자를 어둡게(ink) 바꿔 대비를 유지하고, 풀리면 원래 색으로 되돌린다.
func _set_text_focus(b: Button, focused: bool) -> void:
	for n in b.find_children("*", "Label", true, false):
		var l := n as Label
		if not l.has_meta("base_color"):
			l.set_meta("base_color", l.get_theme_color("font_color"))
		var base: Color = l.get_meta("base_color")
		l.add_theme_color_override("font_color", Color(UiKit.C_INK, maxf(base.a, 0.7)) if focused else base)
