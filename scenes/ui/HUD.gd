extends CanvasLayer

## 스테이지 HUD + 결과 오버레이. 스테이지 루트의 직접 자식으로 둔다.
## UI 노드는 코드로 만든다(색은 docs/ASSETS.md 팔레트 토큰).

const C_INK := UiKit.C_INK
const C_HULL := UiKit.C_HULL
const C_ACCENT := UiKit.C_ACCENT
const C_GOAL := UiKit.C_GOAL
const C_DANGER := UiKit.C_DANGER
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
	panel.add_child(UiKit.star_row(stars, 48))
	panel.add_child(_label("남은 연료 %d%%" % roundi(fuel_ratio * 100.0), 18, C_HULL, true))
	var buttons: Array[Button] = []
	var id := str(_stage.get("stage_id"))
	if GameState.has_next_stage(id):
		buttons.append(_button("다음 스테이지", GameState.goto_next_stage))
	elif GameState.is_final_stage(id):
		buttons.append(_button("엔딩 보기", GameState.goto_ending))
	else:
		buttons.append(_button("스테이지 선택", GameState.goto_stage_select))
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
	return UiKit.label(text, size, color, centered)


func _button(text: String, cb: Callable) -> Button:
	return UiKit.button(text, cb)


func _box(fill: Color, border: Color, border_w: int, radius: int) -> StyleBoxFlat:
	return UiKit.box(fill, border, border_w, radius)
