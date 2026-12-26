extends Control

## 스테이지 선택(UI 개편 2026-12-08, 설계 3절): 왼쪽 단원 목록 · 가운데 별자리 지도(칸 = 자전하는 대표 천체) · 오른쪽 정보 패널.
## 페이지 = 단원 하나(T95b, `GameState.UNITS`의 한 줄): 단원 1은 10칸(5×2), 그 뒤는 5칸 별자리를 지도 전체에 키워 그린다. 페이지 제목(_unit_label) = 단원 번호·이름·칸 범위.
## 키보드: 방향키 이동(가장자리 칸에서 ←/→는 페이지 넘김), Q/E·PageUp/PageDown 페이지, Enter·Space 선택, Esc 메뉴.
## 마우스: 행성 클릭, 왼쪽 단원 클릭, 지도 양옆 화살표.

const CELL_SIZE := Vector2(116, 104)
const COLUMNS := 5
const ICON_PX := 34.0
const ICON_PX_BIG := 46.0  ## 5칸 이하 단원 페이지(T95b: 칸이 적으니 키운다)
const UNIT_ROW_H := 34  ## 단원 목록 한 줄(버튼 32 + 간격 2)
const UNIT_NAMES := {1: "첫 궤도들", 2: "박자와 반사", 3: "얼음과 불", 4: "자기장의 들판", 5: "큰 하늘", 6: "별의 곁", 7: "하늘의 길", 8: "바람의 길", 9: "번개의 탑", 10: "자석별", 11: "비틀린 빛", 12: "포대의 선", 13: "얼음 탄", 14: "구조 신호", 15: "덫 놓기", 16: "주황 블랙홀", 17: "격자 너머",
	18: "UNIT18_NAME", 19: "UNIT19_NAME", 20: "UNIT20_NAME", 21: "UNIT21_NAME", 22: "UNIT22_NAME", 23: "UNIT23_NAME",
	24: "UNIT24_NAME", 25: "UNIT25_NAME", 26: "UNIT26_NAME", 27: "UNIT27_NAME",
	28: "UNIT28_NAME", 29: "UNIT29_NAME"}  ## 18~ = 번역 키(tr로 보임, ARCHITECTURE "번역")
## 단원별 별자리 모양(사람: "다 M 자라 별로" → 단원마다 다른 모양). 띠 안 비율 좌표, 스테이지 순서.
## 한 페이지 = 한 단원이라 모양은 늘 지도 전체 띠에 그린다(T95b).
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
	# T109: 12 = 포대 빔(왼쪽 위에서 곧게 내려가는 한 줄, 끝에서 튕겨 오름), 13 = 얼음 결정(오각 고리로 거의 닫힘).
	12: [Vector2(0.06, 0.18), Vector2(0.30, 0.36), Vector2(0.54, 0.54), Vector2(0.78, 0.72), Vector2(0.92, 0.22)],
	13: [Vector2(0.18, 0.56), Vector2(0.36, 0.14), Vector2(0.66, 0.14), Vector2(0.84, 0.56), Vector2(0.52, 0.88)],
	# T117b: 14 = 구조 신호를 받는 접시 안테나(둥근 U 그릇 — 1~13에 U 없음), 15 = 덫(바깥에서 안으로 말려 가운데에서 닫히는 나선).
	14: [Vector2(0.06, 0.24), Vector2(0.22, 0.72), Vector2(0.50, 0.92), Vector2(0.78, 0.72), Vector2(0.94, 0.24)],
	15: [Vector2(0.06, 0.12), Vector2(0.92, 0.18), Vector2(0.86, 0.86), Vector2(0.22, 0.80), Vector2(0.50, 0.46)],
	# T125: 16 = 주황 블랙홀로 떨어지는 갈고리(위에서 평평히 가다 오른쪽 끝에서 아래로 꺾여 안쪽으로 빨려 듦),
	# 17 = 테서랙트 격자(직각으로만 꺾이는 Π — 1~16에 직각 없음).
	16: [Vector2(0.06, 0.20), Vector2(0.32, 0.16), Vector2(0.60, 0.20), Vector2(0.88, 0.46), Vector2(0.64, 0.86)],
	17: [Vector2(0.08, 0.84), Vector2(0.08, 0.22), Vector2(0.50, 0.22), Vector2(0.92, 0.22), Vector2(0.92, 0.84)],
	# T131: 18 = 엉킨 궤도(스스로 교차하는 나비 — 네 모서리를 X로 잇고 위 가운데에서 끝, 1~17에 교차 없음),
	# 19 = 포화를 뚫는 항로(왼쪽 아래에서 오른쪽 위로 곧은 한 줄 — 1~18에 꺾임 없는 직선 없음).
	18: [Vector2(0.08, 0.18), Vector2(0.92, 0.84), Vector2(0.92, 0.18), Vector2(0.08, 0.84), Vector2(0.50, 0.14)],
	19: [Vector2(0.08, 0.84), Vector2(0.29, 0.67), Vector2(0.50, 0.50), Vector2(0.71, 0.33), Vector2(0.92, 0.16)],
	# T135: 20 = 더 뜨겁게·더 차갑게(위아래 폭이 갈수록 벌어지는 지그재그 — 1~19에 진폭이 자라는 모양 없음),
	# 21 = 빨라진 박자(오르내림 간격이 갈수록 좁아지는 지그재그 — x 간격 0.32 → 0.14).
	20: [Vector2(0.06, 0.50), Vector2(0.28, 0.34), Vector2(0.50, 0.70), Vector2(0.72, 0.16), Vector2(0.94, 0.88)],
	21: [Vector2(0.06, 0.80), Vector2(0.38, 0.22), Vector2(0.62, 0.80), Vector2(0.80, 0.22), Vector2(0.94, 0.80)],
	# T140: 22 = 혜성(왼쪽 위 꼬리 끝에서 오른쪽 아래 머리로 휘어 눕고, 점 간격이 머리 쪽으로 좁아짐 — 1~21에 한쪽으로 몰리는 곡선 없음),
	# 23 = 겹쳐 오는 폭풍(좌우로 오가며 아래로 쌓이는 겹 — 1~22에 가로 왕복 없음).
	22: [Vector2(0.06, 0.14), Vector2(0.36, 0.40), Vector2(0.60, 0.60), Vector2(0.78, 0.74), Vector2(0.94, 0.82)],
	23: [Vector2(0.08, 0.14), Vector2(0.90, 0.30), Vector2(0.10, 0.50), Vector2(0.90, 0.68), Vector2(0.30, 0.88)],
	# T146: 24 = 번개 글자 꼴(오른쪽 위에서 왼쪽 아래로 내려가다 가운데에서 한 번 오른쪽으로 되꺾임 — 1~23에 오른쪽 위 시작 없음),
	# 25 = 부풀어 오름(가운데에서 시작해 밖으로 벌어지는 나선 — 15의 거꾸로, 점 간격이 갈수록 넓어짐).
	24: [Vector2(0.90, 0.06), Vector2(0.52, 0.34), Vector2(0.82, 0.58), Vector2(0.38, 0.80), Vector2(0.08, 0.94)],
	25: [Vector2(0.50, 0.48), Vector2(0.66, 0.30), Vector2(0.32, 0.20), Vector2(0.18, 0.80), Vector2(0.92, 0.86)],
	# T150: 26 = 포탄 촉(오른쪽을 향한 쐐기 > — 1~25에 옆으로 누운 V 없음),
	# 27 = 덫 용수철(글자 Z — 위아래 가로줄을 사선이 가운데 칸을 지나 이음, 1~26에 가로줄 둘 없음).
	26: [Vector2(0.10, 0.08), Vector2(0.50, 0.26), Vector2(0.90, 0.50), Vector2(0.50, 0.74), Vector2(0.10, 0.92)],
	27: [Vector2(0.10, 0.10), Vector2(0.90, 0.10), Vector2(0.50, 0.50), Vector2(0.10, 0.90), Vector2(0.90, 0.90)],
	# T155: 28 = 행진하는 발자국(가운데 좁은 폭에서 좌우로 엇갈리며 아래에서 위로 오름 — 23은 넓게 위→아래),
	# 29 = 문틀(마름모 문을 위 꼭짓점부터 시계 방향으로 세 변까지 — 다섯째 점 150 = 문 안 가운데(붕괴 핵, T160). 1~28에 마름모 없음. 납작하게 = 위 꼭짓점에서 내려가는 선이 146 이름을 안 스침).
	28: [Vector2(0.30, 0.92), Vector2(0.62, 0.70), Vector2(0.34, 0.48), Vector2(0.66, 0.27), Vector2(0.38, 0.06)],
	29: [Vector2(0.50, 0.14), Vector2(0.90, 0.50), Vector2(0.50, 0.86), Vector2(0.10, 0.50), Vector2(0.50, 0.50)],
}

var page := 0
var _cells: Array[Button] = []
var _planets: Array[SpinPlanet] = []
var _unit_label: Label
var _prev_btn: Button
var _next_btn: Button
var _map: Control
var _units_box: VBoxContainer
var _units_scroll: ScrollContainer
var _unit_btns: Array[Button] = []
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

	# 왼쪽 단원 목록(T95b: 단원이 많아도 아래 조작 안내와 겹치지 않게 스크롤, 지금 단원이 가운데 오게 맞춘다).
	var caps := UiKit.caps_label("UNITS", 10)
	caps.position = Vector2(28, 92)
	add_child(caps)
	_units_scroll = ScrollContainer.new()
	_units_scroll.position = Vector2(28, 116)
	var list_h := int(get_viewport_rect().size.y) - 116 - 64
	_units_scroll.size = Vector2(194, list_h - list_h % UNIT_ROW_H)
	_units_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(_units_scroll)
	_units_box = VBoxContainer.new()
	_units_box.custom_minimum_size = Vector2(180, 0)
	_units_box.add_theme_constant_override("separation", UNIT_ROW_H - 32)
	_units_scroll.add_child(_units_box)
	_build_units()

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


## 칸 i(0부터)가 있는 페이지 = 그 단원의 `UNITS` 인덱스.
func _page_of(i: int) -> int:
	for p in GameState.UNITS.size():
		if i + 1 >= int(GameState.UNITS[p].first) and i + 1 <= int(GameState.UNITS[p].last):
			return p
	return GameState.UNITS.size() - 1


func page_count() -> int:
	return GameState.UNITS.size()


## 페이지 p의 칸 범위 [x, y) (0부터).
func _page_range(p: int) -> Vector2i:
	var u: Dictionary = GameState.UNITS[p]
	return Vector2i(int(u.first) - 1, mini(int(u.last), GameState.SLOT_COUNT))


## 칸 i 페이지가 5칸 이하(한 줄 별자리)인가.
func _small_page(i: int) -> bool:
	var r := _page_range(_page_of(i))
	return r.y - r.x <= COLUMNS


func _icon_px(i: int) -> float:
	return ICON_PX_BIG if _small_page(i) else ICON_PX


## 가장자리 칸의 ←/→는 포커스 이동 대신 페이지를 넘긴다(포커스 이동보다 먼저 받아야 해서 _input).
func _input(event: InputEvent) -> void:
	var f := get_viewport().gui_get_focus_owner()
	var i := _cells.find(f)
	if i < 0:
		return
	# 왼쪽 열의 ← = 앞 페이지 윗줄 오른쪽 끝 칸, 오른쪽 열(또는 마지막 칸)의 → = 다음 페이지 첫 칸.
	var r := _page_range(page)
	var col := (i - r.x) % COLUMNS
	if event.is_action_pressed("ui_left") and col == 0 and page > 0:
		get_viewport().set_input_as_handled()
		var q := _page_range(page - 1)
		set_page(page - 1, q.x + mini(COLUMNS, q.y - q.x) - 1)
	elif event.is_action_pressed("ui_right") and (col == COLUMNS - 1 or i == r.y - 1) and page < page_count() - 1:
		get_viewport().set_input_as_handled()
		set_page(page + 1, _page_range(page + 1).x)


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
	# 같은 순번 칸으로(새 페이지가 더 짧으면 끝 칸).
	var f := _cells.find(get_viewport().gui_get_focus_owner())
	var q := _page_range(p)
	set_page(p, mini(q.x + f - _page_range(page).x, q.y - 1) if f >= 0 else -1)


## 페이지를 바꾸고 칸 focus_idx(전체 번호)에 포커스. -1이면 그 페이지의 기본 칸.
func set_page(p: int, focus_idx := -1) -> void:
	page = p
	for i in _cells.size():
		_cells[i].visible = _page_of(i) == page
	_unit_label.text = _unit_text(page)
	_arrow_state(_prev_btn, page > 0)
	_arrow_state(_next_btn, page < page_count() - 1)
	_style_units()
	if focus_idx < 0 or focus_idx >= _cells.size() or _page_of(focus_idx) != page:
		focus_idx = _default_cell(page)
	_cells[focus_idx].grab_focus()


## 페이지 제목: 단원 번호 · 이름 · 칸 범위. 예) "단원 2  ·  박자와 반사  ·  11–15"
func _unit_text(p: int) -> String:
	var u: Dictionary = GameState.UNITS[p]
	var r := _page_range(p)
	return "단원 %d  ·  %s  ·  %d–%d" % [u.unit, tr(UNIT_NAMES.get(u.unit, "")), r.x + 1, r.y]


## 왼쪽 단원 목록: 번호 · 이름 · 클리어 수. 한 번만 만들고 페이지가 바뀌면 _style_units가 강조만 바꾼다. 누르면 그 단원 페이지로.
func _build_units() -> void:
	for p in GameState.UNITS.size():
		var u: Dictionary = GameState.UNITS[p]
		var lo := int(u.first)
		var hi := int(u.last)
		var cleared := 0
		for s in range(lo, hi + 1):
			if GameState.is_cleared(GameState.slot_id(s - 1)):
				cleared += 1
		var btn := Button.new()
		btn.focus_mode = Control.FOCUS_NONE
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		btn.custom_minimum_size = Vector2(180, 32)
		btn.text = "%02d   %s" % [u.unit, tr(UNIT_NAMES.get(u.unit, ""))]
		btn.add_theme_font_override("font", UiKit.sans())
		btn.add_theme_font_size_override("font_size", 13)
		btn.add_theme_color_override("font_hover_color", UiKit.C_PERI)
		var n := UiKit.mono_label("%d/%d" % [cleared, hi - lo + 1], 11, UiKit.C_DIM)
		n.mouse_filter = Control.MOUSE_FILTER_IGNORE
		n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		n.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		n.anchor_left = 1.0
		n.anchor_right = 1.0
		n.anchor_bottom = 1.0
		n.offset_left = -60
		n.offset_right = -10
		btn.add_child(n)
		btn.set_meta("count", n)
		btn.pressed.connect(func() -> void: set_page(p))
		_units_box.add_child(btn)
		_unit_btns.append(btn)


## 지금 페이지 단원 = 페리윙클 막대. 목록이 길면 지금 단원 줄이 가운데 오게 스크롤(줄 높이로 계산 — 레이아웃 전에도 맞다).
func _style_units() -> void:
	for p in _unit_btns.size():
		var on := p == page
		var btn := _unit_btns[p]
		btn.add_theme_color_override("font_color", UiKit.C_TEXT if on else UiKit.C_MUTED)
		var st := StyleBoxFlat.new()
		st.bg_color = Color(UiKit.C_PERI, 0.08 if on else 0.0)
		st.border_color = UiKit.C_PERI
		st.border_width_left = 2 if on else 0
		st.content_margin_left = 10
		for k in ["normal", "hover", "pressed", "focus"]:
			btn.add_theme_stylebox_override(k, st)
		(btn.get_meta("count") as Label).add_theme_color_override("font_color", UiKit.C_PERI if on else UiKit.C_DIM)
	var want := maxi(0, page * UNIT_ROW_H - int(_units_scroll.size.y - UNIT_ROW_H) / 2)
	_units_scroll.set_deferred("scroll_vertical", want)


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
	# 게임 화면에서 왔으면 하던 스테이지(깼으면 다음 칸)의 단원·칸(사람 2026-12-13).
	var want := GameState.select_focus_slot
	GameState.select_focus_slot = -1
	if want >= 0 and want < _cells.size():
		set_page(_page_of(want), want)
		return
	var last := 0
	for i in range(1, GameState.SLOT_COUNT):
		if GameState.is_cleared(GameState.slot_id(i - 1)):
			last = i
	set_page(_page_of(last), last)


## 페이지의 기본 칸: 그 페이지 마지막 플레이 가능 칸, 없으면 첫 칸.
func _default_cell(p: int) -> int:
	var r := _page_range(p)
	var pick := r.x
	for i in range(r.x, mini(r.y, _cells.size())):
		if not _cells[i].disabled:
			pick = i
	return pick


func _cell_center(i: int) -> Vector2:
	var u := GameState.unit_of(i)
	var k := i - _page_range(_page_of(i)).x
	var shape: Array = UNIT_SHAPES.get(u, UNIT_SHAPES[7])
	var s: Vector2 = shape[k % shape.size()]
	return _map.size * Vector2(s.x, lerpf(0.04, 0.96, s.y))


## 5칸 페이지의 ↑/↓: 같은 페이지에서 그 방향(dir -1 위, 1 아래)으로 가장 가까운 칸, 없으면 제자리.
func _nearest_v(i: int, r: Vector2i, dir: int) -> int:
	var c := _cell_center(i)
	var best := i
	var best_d := INF
	for j in range(r.x, r.y):
		var d := _cell_center(j) - c
		if j != i and d.y * dir > 20.0 and d.length() < best_d:
			best = j
			best_d = d.length()
	return best


## 칸 = 투명 버튼(행성 + 번호 + 이름). 포커스 표시는 지도(_draw_map)가 궤도 고리·위성으로 그린다.
func _make_cell(i: int) -> Button:
	var id := GameState.slot_id(i)
	var unlocked := GameState.is_slot_unlocked(i)
	var idx := GameState.stage_index(id)
	var built := idx >= 0
	var playable := unlocked and built
	var icon := _icon_px(i)

	var b := Button.new()
	b.custom_minimum_size = CELL_SIZE
	b.size = CELL_SIZE
	b.position = _cell_center(i) - Vector2(CELL_SIZE.x * 0.5, icon * 0.5 + 10)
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
	var pl := SpinPlanet.new(kind, icon, float(i))
	pl.position = Vector2((CELL_SIZE.x - icon) * 0.5, 10)
	if not playable:
		pl.set_spin(0.0)
		pl.set_alpha(0.28)
	b.add_child(pl)
	_planets.append(pl)

	var num := UiKit.mono_label("%d" % (i + 1), 12, UiKit.C_MUTED if playable else UiKit.C_DIM, true)
	num.position = Vector2(0, icon + 18)
	num.size.x = CELL_SIZE.x
	num.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(num)
	var nm := UiKit.label(tr(GameState.SLOT_NAMES[i]) if built else "준비 중", 12, UiKit.C_MUTED if playable else UiKit.C_DIM, true)
	nm.position = Vector2(0, icon + 34)
	nm.size.x = CELL_SIZE.x
	nm.clip_text = true
	nm.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(nm)
	if built and GameState.has_star(id):
		var st := UiKit.label("★", 12, UiKit.C_PEACH)
		st.position = Vector2(CELL_SIZE.x * 0.5 + icon * 0.5 - 2, 2)
		st.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(st)
	b.set_meta("labels", [num, nm])

	# 키 이동: 같은 페이지 안 좌우 = 앞뒤 칸, 위아래 = 10칸 페이지는 줄 바꿈·5칸 페이지는 위/아래로 가장 가까운 칸
	# (가장자리 좌우는 _input이 페이지를 넘긴다).
	var r := _page_range(_page_of(i))
	var k := i - r.x
	var n := r.y - r.x
	if n > COLUMNS:
		b.set_meta("nb", [r.x + maxi(k - 1, 0), r.x + mini(k + 1, n - 1), r.x + (k - COLUMNS if k >= COLUMNS else k),
			r.x + (k + COLUMNS if k + COLUMNS < n else k)])
	else:
		b.set_meta("nb", [r.x + maxi(k - 1, 0), r.x + mini(k + 1, n - 1), _nearest_v(i, r, -1), _nearest_v(i, r, 1)])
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
	_p_title.text = tr(GameState.SLOT_NAMES[i]) if built else "준비 중"
	_p_unit.text = "단원 %d · %s" % [unit, tr(UNIT_NAMES.get(unit, ""))]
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
	var r := _page_range(page)
	var a := r.x
	var b := mini(r.y, _cells.size())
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
		var ring := _icon_px(_focus_i) * 0.5 + 13.0
		_map.draw_arc(c, ring, 0, TAU, 64, Color(UiKit.C_PERI, 0.55), 1.0, true)
		_map.draw_arc(c, ring + 10.0, 0, TAU, 64, Color(UiKit.C_PERI, 0.15), 1.0, true)
		var ang := _orbit_t * 1.3
		_map.draw_circle(c + Vector2(cos(ang), sin(ang)) * ring, 3.0, UiKit.C_TEXT)
