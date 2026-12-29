extends Control

## 스테이지 선택(손글씨 UI 2026-12-28, 설계 3절): 화면 전체 별자리 지도(칸 = 자전하는 대표 천체) + 아래 단원 로마 숫자 + 출발 버튼.
## 페이지 = 단원 하나(T95b, `GameState.UNITS`의 한 줄): 단원 1은 10칸(5×2), 그 뒤는 5칸.
## 키보드: 방향키 이동(가장자리 칸에서 ←/→는 페이지 넘김), Q/E·PageUp/PageDown 페이지, Enter·Space 선택, Esc 메뉴.
## 마우스: 행성 클릭, 아래 단원 숫자 클릭(올리면 이름), 지도 양옆 화살표.

const ARROW := Vector2(48, 92)  ## 양옆 단원 넘김 버튼
const CELL_SIZE := Vector2(180, 130)
const COLUMNS := 5
const ICON_PX := 50.0
const ICON_PX_BIG := 66.0  ## 5칸 이하 단원 페이지(T95b: 칸이 적으니 키운다)
const UNIT_H := 34.0  ## 단원 숫자 하나의 클릭 높이
const C_ALL_STARS := Color("#FFA047")  ## 별을 다 모은 단원(가는 글씨에서도 흰색과 갈리게 피치보다 진한 주황)
const UNIT_ROW_W := 1072.0  ## 단원 숫자 줄 전체 폭(1152 기준) — 남는 폭을 숫자 사이에 고루 나눈다
const UNIT_FONT := "ko"  ## 로마 숫자는 모든 언어에서 같은 손글씨(폭이 좁아 29개가 한 줄에 든다)
const ROMAN := ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"]
const UNIT_NAMES := {1: "UNIT1_NAME", 2: "UNIT2_NAME", 3: "UNIT3_NAME", 4: "UNIT4_NAME", 5: "UNIT5_NAME", 6: "UNIT6_NAME",
	7: "UNIT7_NAME", 8: "UNIT8_NAME", 9: "UNIT9_NAME", 10: "UNIT10_NAME", 11: "UNIT11_NAME", 12: "UNIT12_NAME",
	13: "UNIT13_NAME", 14: "UNIT14_NAME", 15: "UNIT15_NAME", 16: "UNIT16_NAME", 17: "UNIT17_NAME", 18: "UNIT18_NAME",
	19: "UNIT19_NAME", 20: "UNIT20_NAME", 21: "UNIT21_NAME", 22: "UNIT22_NAME", 23: "UNIT23_NAME", 24: "UNIT24_NAME",
	25: "UNIT25_NAME", 26: "UNIT26_NAME", 27: "UNIT27_NAME", 28: "UNIT28_NAME", 29: "UNIT29_NAME"}  ## 번역 키(tr로 보임, ARCHITECTURE "번역")
## 단원별 별자리 모양(사람: "다 M 자라 별로" → 단원마다 다른 모양). 띠 안 비율 좌표, 스테이지 순서.
## 한 페이지 = 한 단원이라 모양은 늘 지도 전체 띠에 그린다(T95b).
const UNIT_SHAPES := {
	1: [Vector2(0.06, 0.40), Vector2(0.25, 0.28), Vector2(0.45, 0.22), Vector2(0.66, 0.12), Vector2(0.90, 0.06),
		Vector2(0.08, 0.76), Vector2(0.27, 0.82), Vector2(0.45, 0.96), Vector2(0.67, 0.88), Vector2(0.90, 0.64)],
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
	29: [Vector2(0.50, 0.06), Vector2(0.90, 0.50), Vector2(0.50, 0.94), Vector2(0.10, 0.50), Vector2(0.50, 0.50)],
}

var page := 0
var _cells: Array[Button] = []
var _planets: Array[SpinPlanet] = []
var _unit_label: Label
var _prev_btn: Button
var _next_btn: Button
var _map: Control
var _unit_title: Label
var _unit_btns: Array[Button] = []
var _focus_i := -1
var _p_title: Label
var _p_stats: Label
var _p_go: Button
var _p_solution: Button  # 해답 문서 링크(깼거나 여러 번 해 본 칸만)
var _orbit_t := 0.0


func _ready() -> void:
	add_child(ObsBackdrop.new())

	_unit_title = UiKit.top_bar(self, tr("UI_BOOK_BACK"), GameState.goto_menu, "", GameState.star_text())
	_unit_label = UiKit.label("", 14, UiKit.C_MUTED, true)
	_unit_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_unit_label)
	_unit_label.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	_unit_label.offset_top = 56

	var dress := UiKit.text_button(tr("UI_DRESS") + "  C", 13, GameState.goto_ship_dress)
	dress.add_theme_color_override("font_color", UiKit.C_MUTED)
	add_child(dress)
	dress.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 24)
	dress.offset_top = 52

	# 지도: 화면 가운데. 칸 이름이 아래로 붙으므로 아래쪽은 단원 숫자 줄까지 여백을 둔다.
	var view := get_viewport_rect().size
	_map = Control.new()
	_map.position = Vector2(90, 122)
	_map.size = Vector2(view.x - 180, view.y - 285)
	_map.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_map.draw.connect(_draw_map)
	add_child(_map)
	for i in GameState.SLOT_COUNT:
		var c := _make_cell(i)
		_map.add_child(c)
		_cells.append(c)
	_prev_btn = _page_button(-1)
	_prev_btn.position = Vector2(12, view.y * 0.5 - 62)
	add_child(_prev_btn)
	_next_btn = _page_button(1)
	_next_btn.position = Vector2(view.x - 12 - ARROW.x, view.y * 0.5 - 62)
	add_child(_next_btn)

	# 아래: 단원 숫자 → 고른 칸 이름·기록 한 줄 → 키 안내. 오른쪽 아래 = 출발.
	var info := HBoxContainer.new()
	info.alignment = BoxContainer.ALIGNMENT_CENTER
	info.add_theme_constant_override("separation", 22)
	add_child(info)
	info.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	info.offset_top = -58
	info.offset_bottom = -30
	info.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_p_title = UiKit.label("", 16, UiKit.C_TEXT)
	info.add_child(_p_title)
	_p_stats = UiKit.label("", 14, UiKit.C_MUTED)
	info.add_child(_p_stats)
	_p_solution = UiKit.text_button(tr("UI_SOLUTION"), 14, func() -> void: GameState.open_solution(GameState.slot_id(_focus_i)))
	_p_solution.add_theme_color_override("font_color", UiKit.C_PERI)
	for st in ["normal", "hover", "pressed", "focus"]:  # 줄 높이를 늘리지 않게(아래 키 안내와 붙는다)
		_p_solution.add_theme_stylebox_override(st, StyleBoxEmpty.new())
	info.add_child(_p_solution)
	_build_units()
	_p_go = UiKit.button(tr("UI_LAUNCH"), _go_focused, Vector2(150, 48), true)
	_p_go.focus_mode = Control.FOCUS_NONE
	add_child(_p_go)
	_p_go.position = Vector2(view.x - 178, view.y - 68)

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
	elif event.is_action_pressed("ui_right") and (col == COLUMNS - 1 or i == r.y - 1) and page < GameState.open_unit_count() - 1:
		get_viewport().set_input_as_handled()
		set_page(page + 1, _page_range(page + 1).x)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		GameState.goto_menu()
	elif event is InputEventKey and event.pressed and not event.echo:
		var k := (event as InputEventKey).keycode
		if k == KEY_C:
			get_viewport().set_input_as_handled()
			GameState.goto_ship_dress()
		elif k == KEY_Q or k == KEY_PAGEUP:
			get_viewport().set_input_as_handled()
			_turn(-1)
		elif k == KEY_E or k == KEY_PAGEDOWN:
			get_viewport().set_input_as_handled()
			_turn(1)


func _turn(d: int) -> void:
	var p := clampi(page + d, 0, GameState.open_unit_count() - 1)
	if p == page:
		return
	# 같은 순번 칸으로(새 페이지가 더 짧으면 끝 칸).
	var f := _cells.find(get_viewport().gui_get_focus_owner())
	var q := _page_range(p)
	set_page(p, mini(q.x + f - _page_range(page).x, q.y - 1) if f >= 0 else -1)


## 페이지를 바꾸고 칸 focus_idx(전체 번호)에 포커스. -1이면 그 페이지의 기본 칸.
func set_page(p: int, focus_idx := -1) -> void:
	page = clampi(p, 0, GameState.open_unit_count() - 1)
	for i in _cells.size():
		_cells[i].visible = _page_of(i) == page
	_unit_title.text = tr(UNIT_NAMES.get(GameState.UNITS[page].unit, ""))
	_unit_label.text = _unit_text(page)
	_arrow_state(_prev_btn, page > 0)
	_arrow_state(_next_btn, page < GameState.open_unit_count() - 1)
	_style_units()
	if focus_idx < 0 or focus_idx >= _cells.size() or _page_of(focus_idx) != page:
		focus_idx = _default_cell(page)
	Audio.grab_quietly(_cells[focus_idx])


## 제목 아래 줄: 단원 번호 · 칸 범위 · 별 수. 예) "단원 2  ·  11–15  ·  ★ 3/5"
func _unit_text(p: int) -> String:
	var u: Dictionary = GameState.UNITS[p]
	var r := _page_range(p)
	return "%s  ·  %d–%d  ·  ★ %d/%d" % [tr("UI_UNIT") % u.unit, r.x + 1, r.y, _count_in(p, GameState.has_star), r.y - r.x]


func _count_in(p: int, has: Callable) -> int:
	var r := _page_range(p)
	var n := 0
	for i in range(r.x, r.y):
		if has.call(GameState.slot_id(i)):
			n += 1
	return n


static func roman(n: int) -> String:
	return "X".repeat(floori(n / 10.0)) + str(ROMAN[n % 10])


## 단원 로마 숫자(사람 2026-12-28, 스테이지 번호와 헷갈리지 않게): 주황 = 별을 다 모음, 흰색 = 다 깸, 흐림 = 아직.
## 안 열린 단원은 숫자도 안 보인다(단원이 몇 개인지 모르게). 지금 단원 = 크게 + 붓 밑줄(색은 그대로). 올리면 단원 이름, 누르면 그 단원으로.
func _build_units() -> void:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 0)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(row)
	var font := UiKit.hand_font(UNIT_FONT)
	var px := UiKit.hand_size(15, UNIT_FONT)
	var text_w := 0.0
	for u: Dictionary in GameState.UNITS:
		text_w += font.get_string_size(roman(int(u.unit)), HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var gap := (UNIT_ROW_W - text_w) / GameState.UNITS.size()
	for p in GameState.UNITS.size():
		var u: Dictionary = GameState.UNITS[p]
		var n := int(u.last) - int(u.first) + 1
		var col := UiKit.C_DIM
		if _count_in(p, GameState.has_star) == n:
			col = C_ALL_STARS
		elif _count_in(p, GameState.is_cleared) == n:
			col = UiKit.C_TEXT
		var btn := Button.new()
		btn.focus_mode = Control.FOCUS_NONE
		btn.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		var text := roman(int(u.unit))
		var w := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x + gap
		btn.custom_minimum_size = Vector2(w, UNIT_H)
		btn.tooltip_text = "%d. %s" % [u.unit, tr(UNIT_NAMES.get(u.unit, ""))]
		var empty := StyleBoxEmpty.new()
		for k in ["normal", "hover", "pressed", "focus"]:
			btn.add_theme_stylebox_override(k, empty)
		btn.draw.connect(_draw_unit.bind(btn, p, text, col))
		btn.pressed.connect(func() -> void: set_page(p))
		row.add_child(btn)
		_unit_btns.append(btn)
	var view := get_viewport_rect().size
	row.position = Vector2(0, view.y - 106)
	row.size = Vector2(view.x, UNIT_H)
	var hint := UiKit.label(tr("UI_SELECT_HINT"), 12, UiKit.C_DIM, true)
	hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(hint)
	hint.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 4)


func _draw_unit(btn: Button, p: int, text: String, col: Color) -> void:
	var font := UiKit.hand_font(UNIT_FONT)
	var now := p == page
	var px := roundi(UiKit.hand_size(15, UNIT_FONT) * (1.25 if now else (1.12 if btn.is_hovered() else 1.0)))
	var w := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	if col == UiKit.C_DIM and (now or btn.is_hovered()):
		col = UiKit.C_MUTED
	btn.draw_string(font, Vector2((btn.size.x - w) * 0.5, UNIT_H * 0.5 + px * 0.32), text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, col)
	if now:
		var y := UNIT_H - 3.0
		var h := maxf(w, 14.0) * 0.5 + 3.0
		var cx := btn.size.x * 0.5
		btn.draw_polyline(PackedVector2Array([Vector2(cx - h, y), Vector2(cx - h * 0.2, y - 1.5), Vector2(cx + h, y + 0.5)]), UiKit.C_TEXT, 2.5, true)


func _style_units() -> void:
	var open := GameState.open_unit_count()
	for p in _unit_btns.size():
		_unit_btns[p].visible = p < open
		_unit_btns[p].queue_redraw()


## 첫·마지막 단원에서는 그쪽 화살표를 숨긴다(자리는 그대로).
func _arrow_state(b: Button, on: bool) -> void:
	b.disabled = not on
	b.modulate.a = 1.0 if on else 0.0
	b.mouse_filter = Control.MOUSE_FILTER_STOP if on else Control.MOUSE_FILTER_IGNORE


## 양옆 단원 넘김: 출발 버튼처럼 손그림 피치 테두리 + 굵은 흰 꺾쇠(사람 2026-12-28: 더 잘 보이게).
func _page_button(d: int) -> Button:
	var b := UiKit.button("", _turn.bind(d), ARROW, true)
	b.focus_mode = Control.FOCUS_NONE
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	b.draw.connect(func() -> void:
		var c := b.size * 0.5
		var kx := 8.0 * d
		b.draw_polyline(PackedVector2Array([c + Vector2(-kx, -17), c + Vector2(kx, 0), c + Vector2(-kx, 17)]),
			UiKit.C_SEL if b.is_hovered() else UiKit.C_TEXT, 5.0, true))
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

	var line := HBoxContainer.new()
	line.alignment = BoxContainer.ALIGNMENT_CENTER
	line.add_theme_constant_override("separation", 4)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(line)
	line.position = Vector2(0, icon + 17)
	line.size.x = CELL_SIZE.x
	var num := UiKit.label("%d" % (i + 1), 15, UiKit.C_TEXT if playable else UiKit.C_DIM)
	num.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.add_child(num)
	if built and GameState.is_cleared(id):
		line.add_child(UiKit.star_icon(GameState.has_star(id), 18))
	var nm := UiKit.label(tr(GameState.SLOT_NAMES[i]) if built else tr("UI_SOON"), 13, UiKit.C_MUTED if playable else UiKit.C_DIM, true)
	nm.position = Vector2(0, icon + 39)
	nm.size.x = CELL_SIZE.x
	nm.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART  # 긴 이름(다른 언어)은 두 줄
	nm.add_theme_constant_override("line_spacing", -6)
	nm.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(nm)
	for l: Label in [num, nm]:  # 별자리 선이 지나가도 읽히게
		l.add_theme_color_override("font_outline_color", UiKit.C_BG)
		l.add_theme_constant_override("outline_size", 8)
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
		(labels[0] as Label).add_theme_color_override("font_color", UiKit.C_SEL if on else UiKit.C_TEXT)
		(labels[1] as Label).add_theme_color_override("font_color", UiKit.C_TEXT if on else UiKit.C_MUTED)
		_planets[i].set_spin(0.55 if on else 0.18)


func _update_panel(i: int) -> void:
	var id := GameState.slot_id(i)
	var built := GameState.stage_index(id) >= 0
	_p_title.text = "%d. %s" % [i + 1, tr(GameState.SLOT_NAMES[i]) if built else tr("UI_SOON")]
	if not built:
		_p_stats.text = tr("UI_SOON")
	elif not GameState.is_slot_unlocked(i):
		_p_stats.text = tr("UI_SLOT_LOCKED")
	else:
		var best := GameState.get_best_fuel(id)
		_p_stats.text = "%s  ·  %s" % [
			tr("UI_BEST_FUEL") % (("%d%%" % roundi(best * 100.0)) if GameState.is_cleared(id) else "–"),
			tr("UI_ATTEMPTS") % int(GameState.get_stat(id, "attempts"))]
	_p_go.disabled = _cells[i].disabled
	_p_solution.visible = built and GameState.is_slot_unlocked(i) and GameState.solution_ready(id, true)


func _go_focused() -> void:
	if _focus_i >= 0 and not _cells[_focus_i].disabled:
		GameState.goto_stage(GameState.slot_id(_focus_i))


## 지도: 칸 사이 선(같은 단원끼리, 깬 구간 = 피치, 아니면 점선) + 지금 칸 궤도 고리·위성.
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
			_map.draw_line(p, q, Color(UiKit.C_SEL, 0.65), 2.5, true)
		else:
			_map.draw_dashed_line(p, q, UiKit.C_DIM, 2.0, 8.0, true)
	if _focus_i >= a and _focus_i < b:
		var c := _cell_center(_focus_i) + ic
		var ring := _icon_px(_focus_i) * 0.5 + 8.0
		_map.draw_arc(c, ring, 0, TAU, 64, Color(UiKit.C_SEL, 0.9), 2.5, true)
		var ang := _orbit_t * 1.3
		_map.draw_circle(c + Vector2(cos(ang), sin(ang)) * ring, 3.0, UiKit.C_TEXT)
