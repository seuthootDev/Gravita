extends CanvasLayer

## 스테이지 HUD + 결과 오버레이. 스테이지 루트의 직접 자식으로 둔다.
## UI 노드는 코드로 만든다(색은 docs/ASSETS.md 팔레트 토큰).

const C_INK := Color("#0B1020")
const C_HULL := Color("#D8DEE9")
const C_ACCENT := Color("#4FD1FF")
const C_GOAL := Color("#7CFFB2")
const C_DANGER := Color("#FF4D6D")
const TEX_STAR_ON := preload("res://assets/svg/ui/star_on.svg")
const TEX_STAR_OFF := preload("res://assets/svg/ui/star_off.svg")
## 결과 패널이 뜬 직후 Space를 누르고 있던 입력이 버튼을 누르지 않게 막는 시간(초).
const BUTTON_ARM_DELAY := 0.4

var _stage: Node
var _fuel_bar: ProgressBar
var _fuel_fill: StyleBoxFlat
var _overlay: Control


func _ready() -> void:
	layer = 10
	_stage = get_parent()
	_build_hud()
	if _stage and _stage.has_signal("stage_cleared"):
		_stage.stage_cleared.connect(_on_cleared)
		_stage.stage_failed.connect(_on_failed)


func _process(_delta: float) -> void:
	if _stage and _stage.has_method("fuel_ratio"):
		var r: float = _stage.fuel_ratio()
		_fuel_bar.value = r * 100.0
		_fuel_fill.bg_color = C_DANGER if r < 0.25 else C_ACCENT


# --- HUD -----------------------------------------------------------------

func _build_hud() -> void:
	var box := VBoxContainer.new()
	box.position = Vector2(24, 18)
	box.add_theme_constant_override("separation", 6)
	add_child(box)

	var title := _label(str(_stage.get("display_name")) if _stage else "", 22, C_HULL)
	box.add_child(title)

	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	box.add_child(row)
	row.add_child(_label("연료", 16, C_HULL))
	_fuel_bar = ProgressBar.new()
	_fuel_bar.custom_minimum_size = Vector2(240, 14)
	_fuel_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_fuel_bar.show_percentage = false
	_fuel_bar.value = 100.0
	var bg := _box(Color(C_INK, 0.85), Color(C_ACCENT, 0.55), 1, 7)
	_fuel_fill = _box(C_ACCENT, Color(0, 0, 0, 0), 0, 7)
	_fuel_bar.add_theme_stylebox_override("background", bg)
	_fuel_bar.add_theme_stylebox_override("fill", _fuel_fill)
	row.add_child(_fuel_bar)

	var hint := _label("Space 추진   ·   R 재시작   ·   Esc 메뉴", 15, Color(C_HULL, 0.7))
	hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	hint.position = Vector2(24, hint.position.y - 36)
	add_child(hint)


# --- 결과 오버레이 ---------------------------------------------------------

func _on_cleared(stars: int, fuel_ratio: float) -> void:
	var panel := _open_panel("STAGE CLEAR", C_GOAL)
	var star_row := HBoxContainer.new()
	star_row.alignment = BoxContainer.ALIGNMENT_CENTER
	star_row.add_theme_constant_override("separation", 12)
	for i in 3:
		var t := TextureRect.new()
		t.texture = TEX_STAR_ON if i < stars else TEX_STAR_OFF
		t.custom_minimum_size = Vector2(48, 48)
		t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		star_row.add_child(t)
	panel.add_child(star_row)
	panel.add_child(_label("남은 연료 %d%%" % roundi(fuel_ratio * 100.0), 18, C_HULL, true))
	var buttons: Array[Button] = []
	var id := str(_stage.get("stage_id"))
	if GameState.has_next_stage(id):
		buttons.append(_button("다음 스테이지", GameState.goto_next_stage))
	else:
		buttons.append(_button("메뉴로", GameState.goto_stage_select))
	buttons.append(_button("다시 하기", GameState.restart_stage))
	_add_buttons(panel, buttons)


func _on_failed(reason: String) -> void:
	var panel := _open_panel("실패", C_DANGER)
	panel.add_child(_label(GameState.fail_text(reason), 20, C_HULL, true))
	_add_buttons(panel, [_button("다시 하기", GameState.restart_stage)] as Array[Button])


func _open_panel(title: String, color: Color) -> VBoxContainer:
	_overlay = Control.new()
	_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_overlay)
	var dim := ColorRect.new()
	dim.color = Color(C_INK, 0.45)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_overlay.add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_overlay.add_child(center)
	var pc := PanelContainer.new()
	pc.custom_minimum_size = Vector2(380, 0)
	var sb := _box(Color(C_INK, 0.94), color, 2, 14)
	sb.content_margin_left = 32
	sb.content_margin_right = 32
	sb.content_margin_top = 24
	sb.content_margin_bottom = 24
	pc.add_theme_stylebox_override("panel", sb)
	center.add_child(pc)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 16)
	pc.add_child(v)
	v.add_child(_label(title, 34, color, true))
	return v


func _add_buttons(panel: VBoxContainer, buttons: Array[Button]) -> void:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 14)
	panel.add_child(row)
	for b in buttons:
		b.disabled = true
		row.add_child(b)
	await get_tree().create_timer(BUTTON_ARM_DELAY).timeout
	for b in buttons:
		b.disabled = false
	buttons[0].grab_focus()


# --- 위젯 헬퍼 -------------------------------------------------------------

func _label(text: String, size: int, color: Color, centered := false) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	if centered:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return l


func _button(text: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(140, 42)
	b.add_theme_font_size_override("font_size", 18)
	b.add_theme_color_override("font_color", C_HULL)
	b.add_theme_color_override("font_focus_color", C_INK)
	b.add_theme_color_override("font_hover_color", C_INK)
	b.add_theme_stylebox_override("normal", _box(Color(C_INK, 0.9), Color(C_ACCENT, 0.7), 2, 8))
	b.add_theme_stylebox_override("hover", _box(C_ACCENT, C_ACCENT, 2, 8))
	b.add_theme_stylebox_override("focus", _box(C_ACCENT, C_HULL, 2, 8))
	b.add_theme_stylebox_override("pressed", _box(C_ACCENT.darkened(0.2), C_ACCENT, 2, 8))
	b.add_theme_stylebox_override("disabled", _box(Color(C_INK, 0.9), Color(C_ACCENT, 0.3), 2, 8))
	b.pressed.connect(cb)
	return b


func _box(fill: Color, border: Color, border_w: int, radius: int) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = fill
	s.border_color = border
	s.set_border_width_all(border_w)
	s.set_corner_radius_all(radius)
	s.anti_aliasing = true
	return s
