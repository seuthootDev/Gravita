extends Control

## 스테이지 선택: 5칸 가로 그리드. 칸 상태 = 잠김 / 준비 중(해금됐지만 미제작) / 플레이 가능(별 0~3).
## 키보드: ←/→ 이동, Enter·Space 선택, Esc 메뉴. 마우스: 클릭.

const CELL_SIZE := Vector2(184, 224)

var _cells: Array[Button] = []


func _ready() -> void:
	var root := VBoxContainer.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.alignment = BoxContainer.ALIGNMENT_CENTER
	root.add_theme_constant_override("separation", 28)
	add_child(root)

	root.add_child(UiKit.label("스테이지 선택", 38, UiKit.C_HULL, true))

	var total := HBoxContainer.new()
	total.alignment = BoxContainer.ALIGNMENT_CENTER
	total.add_theme_constant_override("separation", 8)
	total.add_child(UiKit.icon(UiKit.TEX_STAR_ON, 26))
	total.add_child(UiKit.label("%d / %d" % [GameState.total_stars(), GameState.SLOT_COUNT * 3], 20, UiKit.C_HULL))
	root.add_child(total)

	var grid := HBoxContainer.new()
	grid.alignment = BoxContainer.ALIGNMENT_CENTER
	grid.add_theme_constant_override("separation", 20)
	root.add_child(grid)
	for i in GameState.SLOT_COUNT:
		var c := _make_cell(i)
		grid.add_child(c)
		_cells.append(c)

	var back := UiKit.button("← 메뉴", GameState.goto_menu, Vector2(120, 40))
	back.focus_mode = Control.FOCUS_NONE
	add_child(back)
	back.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_KEEP_SIZE, 24)

	var hint := UiKit.label("← →  선택   ·   Enter 시작   ·   Esc 메뉴", 15, Color(UiKit.C_HULL, 0.6))
	add_child(hint)
	hint.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 30)

	_focus_default()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		GameState.goto_menu()


## 마지막으로 열린 플레이 가능 칸에 포커스. (처음엔 Stage 1)
func _focus_default() -> void:
	var pick := 0
	for i in _cells.size():
		if not _cells[i].disabled:
			pick = i
	_cells[pick].grab_focus()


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
	if playable:
		b.pressed.connect(GameState.goto_stage.bind(id))
		b.focus_entered.connect(_set_text_color.bind(b, UiKit.C_INK))
		b.focus_exited.connect(_set_text_color.bind(b, UiKit.C_HULL))
		b.mouse_entered.connect(b.grab_focus)

	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 10)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(v)

	var dim := 1.0 if playable else 0.45
	v.add_child(_cell_label(str(i + 1), 52, Color(UiKit.C_HULL, dim)))
	var name_l := _cell_label(GameState.SLOT_NAMES[i], 17, Color(UiKit.C_HULL, dim))
	name_l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(name_l)
	if not unlocked:
		var lock := UiKit.icon(UiKit.TEX_LOCK, 40)
		lock.modulate = Color(1, 1, 1, 0.75)
		v.add_child(lock)
	elif not built:
		v.add_child(_cell_label("준비 중", 15, Color(UiKit.C_ACCENT, 0.7)))
	else:
		v.add_child(UiKit.star_row(GameState.get_stars(id), 28))
	return b


func _cell_label(text: String, font_size: int, color: Color) -> Label:
	var l := UiKit.label(text, font_size, color, true)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.custom_minimum_size.x = CELL_SIZE.x - 16
	return l


## 포커스(하이라이트 = 밝은 accent 배경)일 때 칸 안 글자를 어둡게 바꿔 대비를 유지한다.
func _set_text_color(b: Button, color: Color) -> void:
	for l in b.find_children("*", "Label", true, false):
		var a: float = (l as Label).get_theme_color("font_color").a
		(l as Label).add_theme_color_override("font_color", Color(color, a))
