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
## T15d 수치: 연료 바 옆 "62% · 1.24초", 그 아래 "속도 214 · 비행 3.2초".
var _fuel_num: Label
var _info: Label
## 결과 패널에 보여 줄 부스터 구간 최대 개수.
const MAX_SPANS_SHOWN := 3
const C_NUM := Color(UiKit.C_HULL, 0.75)
var _prep: Control


func _ready() -> void:
	layer = 10
	_stage = get_parent()
	_build_hud()
	if _stage and _stage.has_signal("stage_cleared"):
		_stage.stage_cleared.connect(_on_cleared)
		_stage.stage_failed.connect(_on_failed)
	if _stage and _stage.has_signal("stage_launched") and not _stage.get("launched"):
		_build_prep()
		_stage.stage_launched.connect(_on_launched)


func _process(_delta: float) -> void:
	if _stage and _stage.has_method("fuel_ratio"):
		var r: float = _stage.fuel_ratio()
		_fuel_bar.value = r * 100.0
		_fuel_fill.bg_color = C_DANGER if r < 0.25 else C_ACCENT
		_fuel_num.text = "%d%%  ·  %.2f초" % [roundi(r * 100.0), _stage.ship.fuel_remaining]
		_fuel_num.add_theme_color_override("font_color", C_DANGER if r < 0.25 else C_NUM)
		_info.text = _info_text()


## 준비 단계: 스테이지를 연 뒤 지난 시간(출발 타이밍 기억용). 비행 중: 속도 + 출발 뒤 시간.
func _info_text() -> String:
	var f: int = _stage.frame
	var t0: int = _stage.launched_at_frame
	if t0 < 0:
		return "대기 %.1f초" % (f * _stage.DT)
	return "속도 %d  ·  비행 %.1f초" % [roundi(_stage.ship.velocity.length()), (f - t0) * _stage.DT]


# --- HUD -----------------------------------------------------------------

func _build_hud() -> void:
	# 상자 받침은 쓰지 않는다: Stage 1·2·6(y≈120)·4(x≈420, y≈60)의 출발 위치를 가린다(T15d 리뷰).
	# 대신 글자에 ink 외곽선을 둘러 궤도 점선이 가로질러도 읽히게 한다.
	# 세 줄을 촘촘히(위 12, 간격 3): Stage 1·2·6 우주선이 y≈120에서 출발한다.
	var box := VBoxContainer.new()
	box.position = Vector2(24, 12)
	box.add_theme_constant_override("separation", 3)
	add_child(box)

	var title := _hud_label(str(_stage.get("display_name")) if _stage else "", 22, C_HULL)
	box.add_child(title)

	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	box.add_child(row)
	row.add_child(_hud_label("연료", 16, C_HULL))
	_fuel_bar = ProgressBar.new()
	# 180: 수치까지 x≈370 안에 끝나게(Stage 4 출발 위치 x 420).
	_fuel_bar.custom_minimum_size = Vector2(180, 14)
	_fuel_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_fuel_bar.show_percentage = false
	_fuel_bar.value = 100.0
	var bg := _box(Color(C_INK, 0.85), Color(C_ACCENT, 0.55), 1, 7)
	_fuel_fill = _box(C_ACCENT, Color(0, 0, 0, 0), 0, 7)
	_fuel_bar.add_theme_stylebox_override("background", bg)
	_fuel_bar.add_theme_stylebox_override("fill", _fuel_fill)
	row.add_child(_fuel_bar)
	_fuel_num = _hud_label("", 15, C_NUM)
	_fuel_num.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(_fuel_num)
	_info = _hud_label("", 15, C_NUM)
	box.add_child(_info)

	var hint := _label("Enter 출발   ·   Space 추진   ·   R 재시작   ·   Esc 메뉴", 15, Color(C_HULL, 0.7))
	hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	hint.position = Vector2(24, hint.position.y - 36)
	add_child(hint)


# --- 준비 단계 ---------------------------------------------------------------

## 화면 오른쪽 아래: 준비 안내 + "출발" 버튼. 출발하면 지운다.
## 가운데 아래는 Stage1·5 Goal을 가린다(T10 리뷰). 오른쪽 아래 모서리는 Stage 1~5 모두 비어 있다.
func _build_prep() -> void:
	var pc := PanelContainer.new()
	_prep = pc
	pc.anchor_left = 1.0
	pc.anchor_right = 1.0
	pc.anchor_top = 1.0
	pc.anchor_bottom = 1.0
	pc.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	pc.grow_vertical = Control.GROW_DIRECTION_BEGIN
	pc.offset_right = -24
	pc.offset_bottom = -16
	add_child(pc)
	var sb := _box(Color(C_INK, 0.82), Color(C_GOAL, 0.6), 2, 12)
	sb.content_margin_left = 22
	sb.content_margin_right = 12
	sb.content_margin_top = 10
	sb.content_margin_bottom = 10
	pc.add_theme_stylebox_override("panel", sb)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 18)
	pc.add_child(row)
	var tip := _label("준비 — 때를 보고 출발하세요", 18, C_HULL)
	tip.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(tip)
	var b := UiKit.button("출발  (Enter)", _stage.launch, Vector2(150, 42))
	# 포커스를 받지 않는다: 포커스가 있으면 Space(ui_accept)가 버튼을 눌러 출발해 버린다.
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_color_override("font_color", C_GOAL)
	b.add_theme_stylebox_override("normal", _box(Color(C_INK, 0.9), C_GOAL, 2, 8))
	b.add_theme_stylebox_override("hover", _box(C_GOAL, C_GOAL, 2, 8))
	b.add_theme_stylebox_override("pressed", _box(C_GOAL.darkened(0.2), C_GOAL, 2, 8))
	row.add_child(b)


func _on_launched() -> void:
	if _prep:
		_prep.queue_free()
		_prep = null


# --- 결과 오버레이 ---------------------------------------------------------

func _on_cleared(star: bool, fuel_ratio: float) -> void:
	var panel := _open_panel("STAGE CLEAR", C_GOAL)
	var id := str(_stage.get("stage_id"))
	var star_box := HBoxContainer.new()
	star_box.alignment = BoxContainer.ALIGNMENT_CENTER
	star_box.add_theme_constant_override("separation", 12)
	star_box.add_child(UiKit.star_icon(star, 48))
	star_box.add_child(_label("별 획득!" if star else "별을 놓쳤습니다", 20, UiKit.C_STAR if star else Color(C_HULL, 0.6)))
	panel.add_child(star_box)
	panel.add_child(_label("남은 연료 %d%%" % roundi(fuel_ratio * 100.0), 18, C_HULL, true))
	var best := maxf(fuel_ratio, GameState.get_best_fuel(id))
	panel.add_child(_label("최고 기록 %d%%" % roundi(best * 100.0), 15, Color(C_HULL, 0.6), true))
	panel.add_child(_attempt_box())
	var buttons: Array[Button] = []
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
	panel.add_child(_attempt_box())
	_add_buttons(panel, [_button("다시 하기", GameState.restart_stage)] as Array[Button])


## 결과 패널의 "이번 시도" 기록: 다음 시도에서 출발·부스터 타이밍을 조절하게 돕는다.
func _attempt_box() -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 4)
	v.add_child(_label("이번 시도", 14, Color(C_ACCENT, 0.85), true))
	var dt: float = _stage.DT
	var t0: int = _stage.launched_at_frame
	v.add_child(_label("출발  %.2f초 대기 후" % (t0 * dt), 15, C_NUM, true))
	var spans: Array[Vector2i] = _stage.thrust_spans
	var parts: PackedStringArray = []
	for i in mini(spans.size(), MAX_SPANS_SHOWN):
		parts.append("%.2f–%.2f초" % [(spans[i].x - t0) * dt, (spans[i].y - t0) * dt])
	var txt := "없음" if spans.is_empty() else "  ·  ".join(parts)
	if spans.size() > MAX_SPANS_SHOWN:
		txt += "  외 %d회" % (spans.size() - MAX_SPANS_SHOWN)
	v.add_child(_label("부스터  " + txt, 15, C_NUM, true))
	v.add_child(_label("연료 사용 %d%%  ·  최고 속도 %d" % [roundi((1.0 - _stage.fuel_ratio()) * 100.0), roundi(_stage.peak_speed)], 15, C_NUM, true))
	return v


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
	# await 대신 시그널 연결: 0.4초 안에 R로 재시작해 HUD가 해제되면 연결이 끊겨 해제된 객체에서 재개하지 않는다.
	get_tree().create_timer(BUTTON_ARM_DELAY).timeout.connect(_arm_buttons.bind(buttons))


func _arm_buttons(buttons: Array[Button]) -> void:
	for b in buttons:
		b.disabled = false
	buttons[0].grab_focus()


# --- 위젯 헬퍼 -------------------------------------------------------------

func _label(text: String, size: int, color: Color, centered := false) -> Label:
	return UiKit.label(text, size, color, centered)


## 화면 위 HUD 글자: ink 외곽선으로 배경(점선·천체) 위에서도 읽히게.
func _hud_label(text: String, size: int, color: Color) -> Label:
	var l := UiKit.label(text, size, color)
	l.add_theme_color_override("font_outline_color", C_INK)
	l.add_theme_constant_override("outline_size", 5)
	return l


func _button(text: String, cb: Callable) -> Button:
	return UiKit.button(text, cb)


func _box(fill: Color, border: Color, border_w: int, radius: int) -> StyleBoxFlat:
	return UiKit.box(fill, border, border_w, radius)
