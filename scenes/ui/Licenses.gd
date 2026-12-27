extends Control

## TCc 메뉴 "크레딧/라이선스" 화면(PLAN TC): 카드에 없는 저작권·라이선스 원문을 한 열로(LicenseText.sections(true)).
## 위 띠는 구조 도감과 같은 자리(← 메뉴 · 제목). 키보드: ↑↓ 조금, PgUp/PgDn 한 화면, Home/End, Esc 메뉴. 마우스 휠.

const STEP := 40.0
const COL_W := 860.0

var _scroll: ScrollContainer
var _col: VBoxContainer


func _ready() -> void:
	add_child(ObsBackdrop.new())

	var top := Control.new()
	top.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	top.custom_minimum_size = Vector2(0, 60)
	add_child(top)
	var back := UiKit.button(tr("UI_BOOK_BACK"), GameState.goto_menu, Vector2(96, 34))
	back.focus_mode = Control.FOCUS_NONE
	back.position = Vector2(28, 14)
	top.add_child(back)
	var head := UiKit.label(tr("UI_LICENSES_TITLE"), 17, UiKit.C_TEXT)
	head.position = Vector2(160, 19)
	top.add_child(head)
	var rule := ColorRect.new()
	rule.color = UiKit.C_LINE
	rule.anchor_right = 1.0
	rule.offset_top = 60
	rule.offset_bottom = 61
	add_child(rule)

	_scroll = ScrollContainer.new()
	_scroll.anchor_right = 1.0
	_scroll.anchor_bottom = 1.0
	_scroll.offset_top = 76
	_scroll.offset_bottom = -16
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(_scroll)
	var center := CenterContainer.new()
	center.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.add_child(center)
	_col = VBoxContainer.new()
	_col.custom_minimum_size.x = COL_W
	_col.add_theme_constant_override("separation", 10)
	center.add_child(_col)
	for sec in LicenseText.sections(true):
		var t := UiKit.title_label(String(sec[0]), 24, UiKit.C_PEACH)
		_col.add_child(t)
		var body := UiKit.label(String(sec[1]), 14, UiKit.C_MUTED)
		body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		body.custom_minimum_size.x = COL_W
		_col.add_child(body)
		var gap := Control.new()
		gap.custom_minimum_size.y = 24
		_col.add_child(gap)


func section_count() -> int:
	return LicenseText.sections(true).size()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		GameState.goto_menu()
		return
	if not (event is InputEventKey and event.pressed):
		return
	var page := _scroll.size.y - STEP
	match (event as InputEventKey).keycode:
		KEY_UP: _scroll.scroll_vertical -= int(STEP)
		KEY_DOWN: _scroll.scroll_vertical += int(STEP)
		KEY_PAGEUP: _scroll.scroll_vertical -= int(page)
		KEY_PAGEDOWN, KEY_SPACE: _scroll.scroll_vertical += int(page)
		KEY_HOME: _scroll.scroll_vertical = 0
		KEY_END: _scroll.scroll_vertical = int(_scroll.get_v_scroll_bar().max_value)
		_: return
	get_viewport().set_input_as_handled()
