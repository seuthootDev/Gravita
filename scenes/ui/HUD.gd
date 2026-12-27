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
const CREDITS_DELAY := 0.8  # TC: 150 WIN 뒤 흰 번짐이 다 찬 채 머무는 시간(초)

var _stage: Node
var _fuel_bar: ProgressBar
var _fuel_fill: StyleBoxFlat
var _overlay: Control
## T107 결과 패널 접기(V): 패널(가운데 상자)·어둡게 깐 막·접혔을 때 안내 줄.
var _result_panel: Control
var _result_dim: Control
var _result_hint: Label
## T15d 수치: 연료 바 옆 "62% · 1.24초", 그 아래 "속도 214 · 비행 3.2초".
var _fuel_num: Label
var _info: Label
## T30 열 게이지(화염 행성이 있는 스테이지만). 연료 줄과 같은 모양, 정보 줄 아래.
var _heat_bar: ProgressBar
var _heat_fill: StyleBoxFlat
var _heat_num: Label
const C_HEAT := Color("#FFB547")
## 결과 패널에 보여 줄 부스터 구간 최대 개수.
const MAX_SPANS_SHOWN := 3
const C_NUM := Color(UiKit.C_HULL, 0.75)
## 준비 단계 오른쪽 아래 묶음(아이템 바 + 출발 패널). 출발하면 통째로 지운다.
var _prep: Control
## 준비 단계 맨 아랫줄(T56): [우주선 아이템 패널] [출발 버튼]. 아이템 바 높이를 늘리지 않으려고 우주선 아이템은 여기 둔다.
var _prep_bottom: HBoxContainer
## T20 아이템 화면. 인벤토리가 비었고 건 것도 없으면 만들지 않는다(_items_on=false).
var _items_on := false
var _item_buttons := {}  # 아이템 id -> Button
var _item_keys := []  # 바에 보이는 아이템 = 버튼·숫자 키 순서(GameState.shown_items, T29)
var _item_compact := false  # 3종 이상이면 버튼에 이름을 빼고 안내 줄에 적는다(바 자리 그대로, T29)
var _item_hint: Label
var _selected := ""
var _targets: Array[Node2D] = []  # 중력원, x→y 순(Tab 순서)
var _marks := {}  # 중력원 -> ItemMark
var _cursor := -1
var _hover: Node2D
var _hint_override := ""
## T48 큰 맵 둘러보기 안내 줄(준비 단계만).
var _look_hint: Label
## T96f 가림 사각형 출처: 왼쪽 위 글자 묶음, 아래 조작 안내 줄(둘 다 비행 중에도 남는다).
var _top_box: Control
var _key_hint: Control
## T126a 테서랙트 층 표시(위 가운데 "본 맵 · 테서랙트 · 본 맵", 지금 층 밝게). 테서랙트 스테이지만.
var _layer_box: Control
var _layer_labels: Array[Label] = []
const C_TESS := Color(1.0, 0.70, 0.36)
## 클릭 판정: 중심에서 몸체 반경 + PICK_PAD 안(최소 PICK_MIN).
const PICK_PAD := 18.0
const PICK_MIN := 30.0
const ITEM_BAR_MIN_W := 0.0  # 사람 2026-12-17: 창을 컴팩트하게 — 폭 = 버튼 줄, 안내 줄은 그 폭에서 줄바꿈
## 아이템 창 접기·반투명(사람 2026-12-13: 아이템 창이 맵을 가린다). 패널 = 아이템 바·SHIP 패널.
## 평소 = 반투명(ITEMS_IDLE_ALPHA), 마우스를 올리거나 아이템을 고르는 중 = 진하게. H 또는 접기 버튼 = 접고 펼침(저장됨).
const ITEMS_IDLE_ALPHA := 0.6
const ITEMS_FADE_SPEED := 6.0
const PREF_ITEMS_COLLAPSED := "items_collapsed"
var _item_panels: Array[Control] = []
var _items_toggle: Button
var _items_body: VBoxContainer  # 카드 위: 천체 줄 + 안내 줄(접으면 숨김)
var _items_foot: HBoxContainer  # 카드 아래: 우주선 줄 + 접기 버튼
var _items_ship_row: HBoxContainer  # 우주선 아이템(없으면 null)
var _items_collapsed := false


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
		var sid := str(_stage.get("stage_id"))
		# INBOX 2026-12-17: 테서랙트 스테이지도 본 맵 1 준비 단계부터 아이템 바(본 맵 2 준비 단계에 다시 만든다).
		# HUD _ready는 스테이지 _ready보다 먼저라, 테서랙트는 오렌지 요소가 트리에서 빠진 뒤(스테이지 ready)에 모은다.
		var tess: bool = _stage.has_method("has_tesseract") and _stage.has_tesseract()
		if _stage.has_method("arm_item") and (GameState.has_any_item() or not GameState.armed_items(sid).is_empty()):
			if tess:
				_stage.ready.connect(_build_items_main1, CONNECT_ONE_SHOT)
			else:
				_build_items()
	if _stage and _stage.has_method("has_tesseract") and _stage.has_tesseract():
		_build_layer_row()
		_stage.tess_phase_changed.connect(_on_tess_phase)


func _process(delta: float) -> void:
	if not _item_panels.is_empty():
		_fade_item_panels(delta)
	if _stage and _stage.has_method("fuel_ratio"):
		var r: float = _stage.fuel_ratio()
		_fuel_bar.value = r * 100.0
		_fuel_fill.bg_color = C_DANGER if r < 0.25 else C_ACCENT
		_fuel_num.text = "%d%%  ·  %.2f초" % [roundi(r * 100.0), _stage.ship.fuel_remaining]
		_fuel_num.add_theme_color_override("font_color", C_DANGER if r < 0.25 else C_NUM)
		_info.text = _info_text()
		if _heat_bar:
			var h: float = _stage.heat
			_heat_bar.value = h * 100.0
			_heat_fill.bg_color = C_DANGER if h >= 0.7 else C_HEAT
			_heat_num.text = "%d%%" % roundi(h * 100.0)
			_heat_num.add_theme_color_override("font_color", C_DANGER if h >= 0.7 else C_NUM)
	if not _marks.is_empty():
		_refresh_items()


## 준비 단계: 안내 한 줄. 비행 중: 속도 + 출발 뒤 시간.
func _info_text() -> String:
	var f: int = _stage.frame
	var t0: int = _stage.launched_at_frame
	if t0 < 0:
		return "준비 — 때를 보고 출발하세요"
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
	_top_box = box

	var sid0 := str(_stage.get("stage_id")) if _stage else ""
	var slot := GameState.slot_of(sid0)
	var caps := UiKit.caps_label(("UNIT %02d · STAGE %02d" % [GameState.unit_of(slot), slot + 1]) if slot >= 0 else "TEST", 10, UiKit.C_MUTED)
	caps.add_theme_color_override("font_outline_color", C_INK)
	caps.add_theme_constant_override("outline_size", 4)
	box.add_child(caps)
	var dn := str(_stage.get("display_name")) if _stage else ""
	var title := _hud_label(dn.substr(dn.find("—") + 2) if dn.find("—") >= 0 else dn, 20, C_HULL)
	title.add_theme_font_override("font", UiKit.sans_light())
	box.add_child(title)

	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	box.add_child(row)
	var fl := _hud_label("FUEL", 11, UiKit.C_MUTED)
	fl.add_theme_font_override("font", UiKit.caps_font())
	fl.custom_minimum_size = Vector2(46, 0)
	fl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(fl)
	_fuel_bar = ProgressBar.new()
	# 180: 수치까지 x≈370 안에 끝나게(Stage 4 출발 위치 x 420).
	_fuel_bar.custom_minimum_size = Vector2(180, 4)
	_fuel_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_fuel_bar.show_percentage = false
	_fuel_bar.value = 100.0
	var bg := _box(Color(1, 1, 1, 0.14), Color(0, 0, 0, 0), 0, 0)
	_fuel_fill = _box(C_ACCENT, Color(0, 0, 0, 0), 0, 0)
	_fuel_bar.add_theme_stylebox_override("background", bg)
	_fuel_bar.add_theme_stylebox_override("fill", _fuel_fill)
	row.add_child(_fuel_bar)
	_fuel_num = _hud_label("", 14, C_NUM)
	_fuel_num.add_theme_font_override("font", UiKit.mono())
	_fuel_num.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(_fuel_num)
	_info = _hud_label("", 13, C_NUM)
	_info.add_theme_font_override("font", UiKit.mono())
	box.add_child(_info)
	if _stage and _stage.has_method("has_heat_planet") and _stage.has_heat_planet():
		_build_heat_row(box)

	var hint := UiKit.mono_label("Enter 출발    Space 추진    R 재시작    Esc 메뉴", 13, UiKit.C_MUTED)
	hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	hint.position = Vector2(24, hint.position.y - 36)
	add_child(hint)
	_key_hint = hint
	# T48: 큰 맵 준비 단계에만 둘러보기 키 안내(출발하면 지운다).
	if _stage and _stage.has_method("is_big_map") and _stage.is_big_map() and not _stage.get("launched"):
		_look_hint = UiKit.mono_label("휠 확대·축소    드래그·방향키 이동    F 전체 보기", 13, UiKit.C_PERI)
		_look_hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
		_look_hint.position = Vector2(24, _look_hint.position.y - 60)
		add_child(_look_hint)


## T96f: Goal을 가릴 수 있는 HUD 컨트롤의 화면 사각형(GoalArrow가 매 프레임 읽는다, 좌표 하드코딩 없음).
## 늘 = 왼쪽 위 글자·아래 조작 안내. 준비 단계만 = 둘러보기 안내·준비 묶음(아이템 바 + 출발 줄). 결과 패널은 넣지 않는다.
func goal_cover_rects() -> Array[Rect2]:
	var out: Array[Rect2] = []
	for c in [_top_box, _key_hint, _look_hint, _prep, _layer_box]:
		if c != null and is_instance_valid(c) and (c as Control).is_visible_in_tree() and not (c as Control).is_queued_for_deletion():
			var r := (c as Control).get_global_rect()
			if r.has_area():
				out.append(r)
	return out


## 열 게이지 줄(T30). 이 줄이 있는 스테이지는 HUD가 y≈125까지 내려온다 → 출발 위치를 x<370, y<130에 두지 않는다.
func _build_heat_row(box: VBoxContainer) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	box.add_child(row)
	# "연료"와 같은 폭으로 맞춰 두 바의 왼쪽 끝을 맞춘다.
	var lbl := _hud_label("HEAT", 11, C_HEAT)
	lbl.add_theme_font_override("font", UiKit.caps_font())
	lbl.custom_minimum_size = Vector2(46, 0)
	lbl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(lbl)
	_heat_bar = ProgressBar.new()
	_heat_bar.custom_minimum_size = Vector2(180, 4)
	_heat_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_heat_bar.show_percentage = false
	_heat_bar.value = 0.0
	_heat_fill = _box(C_HEAT, Color(0, 0, 0, 0), 0, 0)
	_heat_bar.add_theme_stylebox_override("background", _box(Color(1, 1, 1, 0.14), Color(0, 0, 0, 0), 0, 0))
	_heat_bar.add_theme_stylebox_override("fill", _heat_fill)
	row.add_child(_heat_bar)
	_heat_num = _hud_label("0%", 14, C_NUM)
	_heat_num.add_theme_font_override("font", UiKit.mono())
	_heat_num.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(_heat_num)


# --- 테서랙트 층 (T126a) ------------------------------------------------------

func _build_layer_row() -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	row.anchor_left = 0.5
	row.anchor_right = 0.5
	row.grow_horizontal = Control.GROW_DIRECTION_BOTH
	row.offset_top = 14
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(row)
	_layer_box = row
	var names := ["본 맵", "테서랙트", "본 맵"]
	if _stage.has_method("tess_layer_count") and _stage.tess_layer_count() == 5:  # T157 이중 테서랙트: 본 맵 셋에 1/3·2/3·3/3
		names = ["본 맵 1/3", "테서랙트", "본 맵 2/3", "테서랙트", "본 맵 3/3"]
	for i in names.size():
		if i > 0:
			var arrow := _hud_label("›", 15, UiKit.C_MUTED)
			row.add_child(arrow)
		var l := _hud_label(("■  " if i % 2 == 1 else "●  ") + names[i], 14, UiKit.C_MUTED)
		row.add_child(l)
		_layer_labels.append(l)
	_show_layer(0)


func _show_layer(ph: int) -> void:
	for i in _layer_labels.size():
		var on := i == ph
		_layer_labels[i].add_theme_color_override("font_color", C_TESS if on else Color(UiKit.C_MUTED, 0.7))
		_layer_labels[i].add_theme_font_size_override("font_size", 15 if on else 13)


## 테서랙트 본 맵 1 아이템 바(force_point로 바로 본 맵 2가 됐으면 _on_tess_phase가 이미 만들었다).
func _build_items_main1() -> void:
	if int(_stage.tess_phase) == 0 and _prep != null and not _items_on:
		_build_items()


## 층이 바뀜: 방이면 표시만, 본 맵 2면 준비 단계를 다시 만든다(출발 버튼 + 아이템 바 + 큰 맵 둘러보기 안내).
func _on_tess_phase(ph: int) -> void:
	var layer: int = int(_stage.get("tess_layer"))  # T157: 층 번호(단일 0~2 = phase와 같음, 이중 0~4)
	_show_layer(layer)
	if ph == 1 or layer == 0:  # 방이면 표시만. 본 맵 층(단일 MAIN2, 이중 MAIN2·MAIN3)이면 준비 단계를 다시
		return
	if _prep:
		_prep.free()
		_prep = null
	_build_prep()
	# 본 맵 1 대상·표시를 버리고 새로 모은다(닫힌 주황 블랙홀은 빠지고 오렌지 요소가 들어온다).
	for n in _marks:
		if is_instance_valid(n) and is_instance_valid(_marks[n]):
			_marks[n].queue_free()
	_marks = {}
	_targets.clear()
	_item_buttons = {}
	_item_panels.clear()
	var sid := str(_stage.get("stage_id"))
	if GameState.has_any_item() or not GameState.armed_items(sid).is_empty():
		_build_items()
	if _look_hint == null and _stage.has_method("is_big_map") and _stage.is_big_map():
		_look_hint = UiKit.mono_label("휠 확대·축소    드래그·방향키 이동    F 전체 보기", 13, UiKit.C_PERI)
		_look_hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
		_look_hint.position = Vector2(24, _look_hint.position.y - 60)
		add_child(_look_hint)


# --- 준비 단계 ---------------------------------------------------------------

## 화면 오른쪽 아래: 준비 안내 + "출발" 버튼. 출발하면 지운다.
## 가운데 아래는 Stage1·5 Goal을 가린다(T10 리뷰). 오른쪽 아래 모서리는 Stage 1~5 모두 비어 있다.
func _build_prep() -> void:
	var dock := VBoxContainer.new()
	_prep = dock
	dock.anchor_left = 1.0
	dock.anchor_right = 1.0
	dock.anchor_top = 1.0
	dock.anchor_bottom = 1.0
	dock.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	dock.grow_vertical = Control.GROW_DIRECTION_BEGIN
	dock.offset_right = -24
	dock.offset_bottom = -16
	dock.add_theme_constant_override("separation", 8)
	dock.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(dock)
	# 출발 버튼만(사람 2026-12-08: 대기 시간은 주기가 있어 정답이 아니다 → LAUNCH 패널·T+ 눈금 뺌).
	_prep_bottom = HBoxContainer.new()
	_prep_bottom.alignment = BoxContainer.ALIGNMENT_END
	_prep_bottom.add_theme_constant_override("separation", 10)
	_prep_bottom.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_prep_bottom.size_flags_horizontal = Control.SIZE_SHRINK_END
	dock.add_child(_prep_bottom)
	var b := LaunchButton.new()
	b.pressed.connect(_stage.launch)
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_prep_bottom.add_child(b)


func _on_launched() -> void:
	if _look_hint:
		_look_hint.queue_free()
		_look_hint = null
	if _prep:
		_prep.queue_free()
		_prep = null
	_item_panels.clear()
	_items_toggle = null
	_items_body = null
	_items_foot = null
	_items_ship_row = null
	# 걸린 링은 비행 중에도 남기고 커서·오버만 지운다.
	_items_on = false
	_selected = ""
	_cursor = -1
	_hover = null


# --- 아이템 (T20) ---------------------------------------------------------------

## 출발 패널 바로 위 "아이템 바"와 중력원마다 ItemMark를 만든다.
func _build_items() -> void:
	_items_on = true
	# T42: 가스 구름(item_target 그룹)도 능력 무효 대상이다.
	for n in get_tree().get_nodes_in_group(Gravity.GROUP) + get_tree().get_nodes_in_group(_stage.ITEM_TARGET_GROUP):
		if n is Node2D and _stage.is_ancestor_of(n) and _stage._is_item_target(str(_stage.get_path_to(n))):
			_targets.append(n)
	_targets.sort_custom(func(a: Node2D, b: Node2D) -> bool:
		return a.global_position.x < b.global_position.x or (a.global_position.x == b.global_position.x and a.global_position.y < b.global_position.y))
	for n in _targets:
		var m := ItemMark.new()
		var r = n.get("body_radius")
		m.body_radius = float(r) if r != null else float(BodyClass.BLACK_HOLE["body"])
		n.add_child(m)
		_marks[n] = m

	var pc := PanelContainer.new()
	pc.size_flags_horizontal = Control.SIZE_SHRINK_END
	# 안내 문구 길이가 바뀌어도 바 폭이 흔들리지 않게(가장 긴 문구 ≈ 440).
	pc.custom_minimum_size = Vector2(ITEM_BAR_MIN_W, 0)
	pc.add_theme_stylebox_override("panel", UiKit.panel_box(7))
	_prep.add_child(pc)
	_prep.move_child(pc, 0)
	_item_panels.append(pc)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 4)
	pc.add_child(v)
	_item_keys = GameState.shown_items()
	# T56: 우주선 아이템(연료·보호막)은 위 줄 "SHIP", 천체 아이템은 아래 줄. 숫자 키는 표 순서 그대로(우주선 아이템이 뒤).
	var body_n := 0
	for item in _item_keys:
		if not GameState.is_ship_item(item):
			body_n += 1
	# 사람 2026-12-17: 천체 아이템·우주선 아이템·접기를 한 카드에(출발 버튼만 따로).
	# 카드 = [천체 줄, 안내 줄](접으면 숨김) + [우주선 줄(접으면 숨김) ··· 접기 버튼].
	_items_body = VBoxContainer.new()
	_items_body.add_theme_constant_override("separation", 4)
	v.add_child(_items_body)
	var foot := HBoxContainer.new()
	foot.add_theme_constant_override("separation", 6)
	v.add_child(foot)
	_items_foot = foot
	var ship_row: HBoxContainer = null
	if body_n < _item_keys.size():
		ship_row = HBoxContainer.new()
		ship_row.add_theme_constant_override("separation", 6)
		foot.add_child(ship_row)
		_items_ship_row = ship_row
		var st := UiKit.caps_label("SHIP", 10)
		st.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		ship_row.add_child(st)
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	foot.add_child(gap)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	_items_body.add_child(row)
	row.visible = body_n > 0
	var title := UiKit.caps_label("ITEMS", 10)
	title.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(title)
	_item_compact = body_n > 2
	# T36: 5종이면 제목을 빼서 바 왼쪽 끝을 4종 때 자리(x≈688)에 둔다(제목까지 두면 x≈630 → Stage 9 별에 닿음). 이름은 안내 줄에 있다.
	title.visible = false  # 사람 2026-12-17 컴팩트: 제목 없음
	for i in _item_keys.size():
		var item: String = _item_keys[i]
		var b := Button.new()
		b.icon = load(GameState.ITEMS[item].icon)
		b.expand_icon = false
		b.add_theme_constant_override("icon_max_width", 22)
		b.add_theme_constant_override("h_separation", 5)
		b.custom_minimum_size = Vector2(0, 32)
		b.focus_mode = Control.FOCUS_NONE
		b.add_theme_font_size_override("font_size", 13)
		b.add_theme_font_override("font", UiKit.mono())
		b.tooltip_text = "%s (%s)  ·  키 %d" % [GameState.ITEMS[item].name, GameState.ITEMS[item].desc, i + 1]
		b.pressed.connect(_on_item_key.bind(item))
		(ship_row if GameState.is_ship_item(item) else row).add_child(b)
		_item_buttons[item] = b
	_item_hint = UiKit.label("", 11, UiKit.C_MUTED)
	# 안내 줄이 바 폭을 늘리지 않게(폭 = 버튼 줄), 길면 줄바꿈.
	_item_hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_item_hint.custom_minimum_size = Vector2(1, 0)
	_items_body.add_child(_item_hint)
	_refresh_items()
	_build_items_toggle()


## 접기 버튼: 출발 줄 맨 왼쪽(접혀도 남는다). 처음 상태 = 저장된 값.
func _build_items_toggle() -> void:
	_items_toggle = Button.new()
	_items_toggle.focus_mode = Control.FOCUS_NONE
	_items_toggle.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_items_toggle.custom_minimum_size = Vector2(0, 32)
	_items_toggle.add_theme_font_override("font", UiKit.mono())
	_items_toggle.add_theme_font_size_override("font_size", 12)
	for st in ["normal", "pressed", "focus"]:
		var bx := _box(Color(C_INK, 0.75), Color(1, 1, 1, 0.11), 1, 3)
		bx.content_margin_left = 10
		bx.content_margin_right = 10
		_items_toggle.add_theme_stylebox_override(st, bx)
	var hv := _box(Color(C_ACCENT, 0.10), Color(C_ACCENT, 0.6), 1, 3)
	hv.content_margin_left = 10
	hv.content_margin_right = 10
	_items_toggle.add_theme_stylebox_override("hover", hv)
	_items_toggle.add_theme_color_override("font_color", Color(C_HULL, 0.8))
	_items_toggle.add_theme_color_override("font_hover_color", C_HULL)
	_items_toggle.pressed.connect(func() -> void: _set_items_collapsed(not _items_collapsed))
	_items_foot.add_child(_items_toggle)
	_set_items_collapsed(bool(GameState.get_pref(PREF_ITEMS_COLLAPSED, false)), false)
	for p in _item_panels:
		p.modulate.a = ITEMS_IDLE_ALPHA


func _set_items_collapsed(v: bool, save := true) -> void:
	_items_collapsed = v
	# 사람 2026-12-17: 접으면 카드 전체를 숨기고, 펼치기 버튼은 카드 없이 출발 버튼 왼쪽에 혼자 둔다.
	# 펼치면 버튼을 다시 카드 아래 줄(우주선 줄 오른쪽 끝)로 옮긴다.
	for p in _item_panels:
		if is_instance_valid(p):
			p.visible = not v
	if _items_toggle and is_instance_valid(_items_toggle):
		var home: Node = _prep_bottom if v else _items_foot
		if home != null and is_instance_valid(home) and _items_toggle.get_parent() != home:
			_items_toggle.reparent(home, false)
			if v:
				home.move_child(_items_toggle, 0)
		# 혼자 있을 때도 다른 카드처럼 평소 반투명(마우스·선택 때 진하게).
		if v:
			_items_toggle.modulate.a = ITEMS_IDLE_ALPHA
		else:
			_items_toggle.modulate.a = 1.0
		_items_toggle.text = ("▴ 아이템  H" if v else "▾ 접기  H")
		_items_toggle.tooltip_text = "아이템 창 펼치기 (H)" if v else "아이템 창 접기 — 맵을 가리지 않게 (H)"
	if save:
		GameState.set_pref(PREF_ITEMS_COLLAPSED, v)


## 평소엔 반투명, 마우스가 패널·접기 버튼 위에 있거나 아이템을 고르는 중이면 진하게.
func _fade_item_panels(delta: float) -> void:
	var mouse := get_viewport().get_mouse_position()
	var active := _selected != ""
	for p in _item_panels:
		if is_instance_valid(p) and p.visible and p.get_global_rect().grow(6).has_point(mouse):
			active = true
	if _items_toggle and is_instance_valid(_items_toggle) and _items_toggle.get_global_rect().has_point(mouse):
		active = true
	var target := 1.0 if active else ITEMS_IDLE_ALPHA
	for p in _item_panels:
		if is_instance_valid(p):
			p.modulate.a = move_toward(p.modulate.a, target, ITEMS_FADE_SPEED * delta)
	if _items_collapsed and _items_toggle and is_instance_valid(_items_toggle):
		_items_toggle.modulate.a = move_toward(_items_toggle.modulate.a, target, ITEMS_FADE_SPEED * delta)


## 숫자 키·버튼: 고르지 않은 아이템이면 고른다. 이미 고른 아이템이면 커서 천체에 걸거나 해제한다(커서가 없으면 선택 취소).
func _on_item_key(item: String) -> void:
	if not _items_on:
		return
	_hint_override = ""
	if GameState.is_ship_item(item):
		# T56: 우주선 아이템은 고르기 없이 바로 걸고 푼다.
		_selected = ""
		if _is_locked(GameState.ship_key(item)):
			_hint_override = tr("UI_ITEM_LOCKED")
		elif _stage.has_ship_item(item):
			_stage.disarm_ship_item(item)
		elif not _stage.arm_ship_item(item):
			_hint_override = "%s: 남은 개수가 없습니다" % GameState.ITEMS[item].name
		_refresh_items()
		return
	if _selected != item:
		if GameState.available_count(str(_stage.stage_id), item) <= 0:
			_selected = ""
			_hint_override = "%s: 남은 개수가 없습니다" % GameState.ITEMS[item].name
		else:
			_selected = item
			if _cursor < 0 and not _targets.is_empty():
				_cursor = 0
	elif _cursor >= 0:
		_apply(_targets[_cursor])
	else:
		_selected = ""
	_refresh_items()


## 천체 하나에 대한 클릭(또는 키로 확정): 고른 아이템을 걸거나 바꾸고, 같은 아이템·고른 것 없음이면 해제한다.
func _apply(n: Node2D) -> void:
	var path := str(_stage.get_path_to(n))
	var cur: String = _stage.items.get(path, "")
	_hint_override = ""
	if _is_locked(path):
		_hint_override = tr("UI_ITEM_LOCKED")
	elif _selected == "" or cur == _selected:
		if cur != "":
			_stage.disarm_item(path)
		else:
			_hint_override = "먼저 아이템을 고르세요 (숫자 키 또는 위 버튼)"
	elif not GameState.item_fits(_selected, n):
		var only := "능력 행성·가스 구름에만" if GameState.ITEMS[_selected].get("target", "") == "ability" else "중력이 있는 천체에만"
		_hint_override = "%s: %s 걸 수 있습니다" % [GameState.ITEMS[_selected].name, only]
	elif not _stage.arm_item(path, _selected):
		_hint_override = "%s: 남은 개수가 없습니다" % GameState.ITEMS[_selected].name
	elif GameState.available_count(str(_stage.stage_id), _selected) <= 0:
		_selected = ""
	_cursor = _targets.find(n)
	_refresh_items()


## 화면(뷰포트) 좌표 → 세계 좌표(카메라 반영).
func _to_world(screen: Vector2) -> Vector2:
	return _stage.get_viewport().get_canvas_transform().affine_inverse() * screen


func _pick(world: Vector2) -> Node2D:
	var best: Node2D = null
	var best_d := INF
	for n in _targets:
		var d := n.global_position.distance_to(world)
		if d <= maxf(_marks[n].body_radius + PICK_PAD, PICK_MIN) and d < best_d:
			best = n
			best_d = d
	return best


func _unhandled_input(event: InputEvent) -> void:
	var vk := event as InputEventKey
	if vk and vk.pressed and not vk.echo and vk.keycode == KEY_V and _result_panel != null and is_instance_valid(_result_panel):
		_toggle_result_panel()
		get_viewport().set_input_as_handled()
		return
	if not _items_on or _stage.launched or _stage.finished:
		return
	if event is InputEventMouseMotion:
		_hover = _pick(_to_world((event as InputEventMouseMotion).position))
		return
	var mb := event as InputEventMouseButton
	if mb and mb.pressed and mb.button_index == MOUSE_BUTTON_LEFT:
		var n := _pick(_to_world(mb.position))
		if n:
			_apply(n)
			get_viewport().set_input_as_handled()
		return
	var k := event as InputEventKey
	if k == null or not k.pressed or k.echo:
		return
	var keys := _item_keys
	var idx := -1
	if k.keycode >= KEY_1 and k.keycode <= KEY_9:
		idx = k.keycode - KEY_1
	elif k.keycode >= KEY_KP_1 and k.keycode <= KEY_KP_9:
		idx = k.keycode - KEY_KP_1
	if k.keycode == KEY_H:
		_set_items_collapsed(not _items_collapsed)
	elif idx >= 0 and idx < keys.size():
		# 접혀 있을 때 숫자 키로 고르면 펼쳐서 무엇을 골랐는지 보이게 한다.
		if _items_collapsed:
			_set_items_collapsed(false)
		_on_item_key(keys[idx])
	elif k.keycode == KEY_TAB and not _targets.is_empty():
		var step := -1 if k.shift_pressed else 1
		_cursor = posmod((_cursor if _cursor >= 0 else (-1 if step > 0 else 0)) + step, _targets.size())
		_hint_override = ""
		_refresh_items()
	elif (k.keycode == KEY_BACKSPACE or k.keycode == KEY_DELETE) and _cursor >= 0:
		var dp := str(_stage.get_path_to(_targets[_cursor]))
		_hint_override = tr("UI_ITEM_LOCKED") if _is_locked(dp) else ""
		_stage.disarm_item(dp)
		_refresh_items()
	elif k.keycode == KEY_ESCAPE and _selected != "":
		_selected = ""
		_hint_override = ""
		_refresh_items()
	else:
		return
	get_viewport().set_input_as_handled()


## 본 맵 1에서 출발할 때 걸려 있던 아이템(본 맵 2에서 풀기·바꾸기 불가).
func _is_locked(path: String) -> bool:
	return _stage.has_method("is_item_locked") and _stage.is_item_locked(path)


## 버튼 글자·모양, 안내 문구, 천체 표시를 현재 상태로 맞춘다(_process에서도 부른다: R 직후 StageBase가 건 아이템을 늦게 읽는다).
func _refresh_items() -> void:
	for i in _targets.size():
		var n := _targets[i]
		if not is_instance_valid(n):
			continue
		var m: ItemMark = _marks[n]
		var it: String = _stage.items.get(str(_stage.get_path_to(n)), "")
		if m.item != it:
			m.item = it
		var c := _items_on and i == _cursor and _selected != ""
		if m.cursor != c:
			m.cursor = c
		var h := _items_on and n == _hover
		if m.hover != h:
			m.hover = h
	if not _items_on or _item_hint == null:
		return
	var sid := str(_stage.stage_id)
	var keys := _item_keys
	for i in keys.size():
		var item: String = keys[i]
		var b: Button = _item_buttons[item]
		var left := GameState.available_count(sid, item)
		var ship_item := GameState.is_ship_item(item)
		# 사람 2026-12-17: 번호 표시 없음(숫자 키는 그대로 동작, 툴팁에 키). 우주선 아이템도 아이콘 + 개수만.
		var t := ("×%d" % left) if (_item_compact or ship_item) else ("%s ×%d" % [GameState.ITEMS[item].short, left])
		if b.text != t:
			b.text = t
		var sel: bool = _stage.has_ship_item(item) if ship_item else item == _selected
		var key := "%s/%s/%s" % [sel, left > 0, b.is_hovered()]
		if b.get_meta("style_key", "") == key:
			continue
		b.set_meta("style_key", key)
		var fill := Color(C_ACCENT, 0.14) if sel else Color(C_INK, 0.9)
		var border := C_ACCENT if sel else Color(1, 1, 1, 0.11)
		for st in ["normal", "hover", "pressed", "focus"]:
			var bx := _box(fill if st != "hover" else Color(C_ACCENT, 0.10), border if st != "hover" else Color(C_ACCENT, 0.6), 1, 3)
			bx.content_margin_left = 6
			bx.content_margin_right = 8
			b.add_theme_stylebox_override(st, bx)
		var fc := C_HULL if left > 0 or sel else Color(C_HULL, 0.4)
		for fk in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]:
			b.add_theme_color_override(fk, fc)
		b.modulate = Color(1, 1, 1, 1.0 if left > 0 or sel else 0.35)
	var hint := _hint_override
	if hint == "":
		var body_keys := keys.filter(func(it: String) -> bool: return not GameState.is_ship_item(it))
		if _selected == "" and body_keys.is_empty():
			hint = "누르면 우주선에 걸림 · 다시 누르면 해제"
		elif _selected == "" and _item_compact:
			var names := []
			for i in keys.size():
				if not GameState.is_ship_item(keys[i]):
					names.append(GameState.ITEMS[keys[i]].short)
			hint = " · ".join(names) + " — 고르고 천체 클릭"
		elif _selected == "":
			hint = "고르고 천체 클릭 · 걸린 천체 클릭 = 해제"
		else:
			hint = "%s (%s) — 천체 클릭 · Esc 취소" % [GameState.ITEMS[_selected].name, GameState.ITEMS[_selected].desc]
	if _item_hint.text != hint:
		_item_hint.text = hint


# --- 결과 오버레이 ---------------------------------------------------------

func _on_cleared(star: bool, _fuel_ratio: float) -> void:
	# TC: 마지막 칸(150) = 패널 없이 흰 번짐이 다 찬 뒤 엔딩 크레딧으로(기록은 win()이 이미 저장).
	# 스테이지가 현재 씬일 때만(ReplayRunner·영상 도구 안에서는 씬을 바꾸지 않고 패널 그대로).
	if GameState.is_final_stage(str(_stage.get("stage_id"))) and get_tree().current_scene == _stage:
		get_tree().create_timer(CREDITS_DELAY).timeout.connect(GameState.goto_credits)
		return
	var panel := _open_panel("STAGE CLEAR", C_GOAL, "클리어")
	var id := str(_stage.get("stage_id"))
	var star_box := HBoxContainer.new()
	star_box.alignment = BoxContainer.ALIGNMENT_CENTER
	star_box.add_theme_constant_override("separation", 12)
	star_box.add_child(UiKit.star_icon(star, 48))
	star_box.add_child(_label("별 획득!" if star else "별을 놓쳤습니다", 20, UiKit.C_STAR if star else Color(C_HULL, 0.6)))
	panel.add_child(star_box)
	panel.add_child(_run_box(id, true))
	# 단원 끝 첫 클리어 보상(T22): win()이 record_clear를 먼저 부르므로 여기서 last_reward가 채워져 있다.
	if not GameState.last_reward.is_empty():
		var parts: PackedStringArray = []
		for item in GameState.last_reward:
			parts.append("%s ×%d" % [GameState.ITEMS[item].name if GameState.ITEMS.has(item) else item, GameState.last_reward[item]])
		panel.add_child(_label("단원 보상  " + "  ·  ".join(parts), 17, UiKit.C_STAR, true))
	if not GameState.last_rescue.is_empty():
		panel.add_child(_rescue_row(GameState.last_rescue))
	var buttons: Array[Button] = []
	if GameState.has_next_stage(id):
		buttons.append(_button("다음 스테이지", GameState.goto_next_stage, true))
	elif GameState.is_final_stage(id):
		buttons.append(_button("엔딩 보기", GameState.goto_credits, true))
	else:
		buttons.append(_button("스테이지 선택", GameState.goto_stage_select))
	buttons.append(_button("다시 하기", GameState.restart_stage))
	_add_buttons(panel, buttons)


## 구조한 채 클리어(INBOX 2026-12-21 10:55): 생명체 그림 + "○○ 구조!" + 처음이면 받은 아이템(아이콘·이름), 아니면 이미 도감에 있다는 줄.
func _rescue_row(r: Dictionary) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 14)
	var art := UiKit.icon(GameState.Rescues.texture(r.index), 64)
	art.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	row.add_child(art)
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 4)
	row.add_child(v)
	v.add_child(_label(tr("UI_RESCUED") % tr(GameState.Rescues.LIST[r.index].name), 18, C_HULL))
	if r.item == "":
		v.add_child(_label(tr("UI_RESCUE_AGAIN"), 13, UiKit.C_MUTED))
		return row
	# 처음 구조 = 우주선 아이템 + 행성 아이템(bonus, INBOX 2026-12-22 18:15) — 한 줄씩.
	for it in [r.item, r.get("bonus", "")]:
		if it == "" or not GameState.ITEMS.has(it):
			continue
		var got := HBoxContainer.new()
		got.add_theme_constant_override("separation", 6)
		got.add_child(UiKit.icon(load(GameState.ITEMS[it].icon), 22))
		got.add_child(_label(tr("UI_RESCUE_ITEM") % tr(GameState.ITEMS[it].name), 14, UiKit.C_STAR))
		v.add_child(got)
	return row


func _on_failed(reason: String) -> void:
	var panel := _open_panel("FAILED", C_DANGER, "실패")
	panel.add_child(_label(GameState.fail_text(reason), 20, C_HULL, true))
	panel.add_child(_run_box(str(_stage.get("stage_id")), false))
	_add_buttons(panel, [_button("다시 하기", GameState.restart_stage, true)] as Array[Button])


## 결과 패널 기록(사람 2026-12-08: 남은 연료·출발 대기는 빼고 플레이 시간 + 부스터를 얼마나·언제 썼는지, 최고 속도는 참고).
## 클리어면 맨 위에 이 스테이지 플레이 시간(머문 시간 합, 재시작 포함) + 시도 횟수.
## 부스터: 쓴 시간 합·횟수 + 비행 타임라인(출발 0초 ~ 끝, 분사 구간 = 페리윙클) + 구간 목록.
func _run_box(id: String, cleared: bool) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	var dt: float = _stage.DT
	var t0: int = _stage.launched_at_frame
	var flight := maxf((_stage.frame - t0) * dt, 0.01)
	var spans: Array[Vector2i] = _stage.thrust_spans
	var burn := 0.0
	for sp in spans:
		burn += (sp.y - sp.x) * dt

	var figs := HBoxContainer.new()
	figs.alignment = BoxContainer.ALIGNMENT_CENTER
	figs.add_theme_constant_override("separation", 40)
	v.add_child(figs)
	if cleared:
		var secs := GameState.get_stat(id, "play_seconds")
		var att := int(GameState.get_stat(id, "attempts"))
		figs.add_child(_figure("PLAY TIME", _clock(secs), ("시도 %d회" % att) if att > 0 else ""))
	figs.add_child(_figure("BOOSTER", "%.2fs" % burn, "%d회" % spans.size() if spans.size() > 0 else "안 씀"))
	figs.add_child(_figure("FLIGHT", "%.1fs" % flight, ""))

	var line := Control.new()
	line.custom_minimum_size = Vector2(330, 30)
	line.draw.connect(_draw_burn_line.bind(line, spans, t0, flight / dt))
	v.add_child(line)
	if not spans.is_empty():
		var parts: PackedStringArray = []
		for i in mini(spans.size(), MAX_SPANS_SHOWN):
			parts.append("%.2f–%.2f" % [(spans[i].x - t0) * dt, (spans[i].y - t0) * dt])
		var txt := "   ".join(parts) + "s"
		if spans.size() > MAX_SPANS_SHOWN:
			txt += "  외 %d회" % (spans.size() - MAX_SPANS_SHOWN)
		v.add_child(UiKit.mono_label(txt, 12, C_NUM, true))
	v.add_child(UiKit.mono_label("최고 속도 %d" % roundi(_stage.peak_speed), 11, UiKit.C_DIM, true))
	return v


## 큰 수치 하나: 캡션 / 값 / 보조 줄.
func _figure(cap: String, value: String, sub: String) -> VBoxContainer:
	var f := VBoxContainer.new()
	f.add_theme_constant_override("separation", 2)
	var c := UiKit.caps_label(cap, 10)
	c.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	f.add_child(c)
	var n := UiKit.mono_label(value, 24, C_HULL, true)
	f.add_child(n)
	f.add_child(UiKit.label(sub, 12, UiKit.C_MUTED, true))
	return f


## 초 → "42.3초" / "3:05" / "1:02:05".
func _clock(secs: float) -> String:
	if secs < 60.0:
		return "%.1fs" % secs
	var t := roundi(secs)
	if t < 3600:
		return "%d:%02d" % [t / 60, t % 60]
	return "%d:%02d:%02d" % [t / 3600, (t / 60) % 60, t % 60]


## 부스터 타임라인: 가는 선 = 비행(출발~끝), 굵은 페리윙클 = 분사 구간, 눈금 = 1초(길면 성기게), 양끝 0s · 끝 시간.
func _draw_burn_line(c: Control, spans: Array[Vector2i], t0: int, total_frames: float) -> void:
	var w := c.size.x
	var y := 9.0
	var dt: float = _stage.DT
	c.draw_line(Vector2(0, y), Vector2(w, y), Color(1, 1, 1, 0.18), 1.0)
	var secs := total_frames * dt
	var step := 1.0
	while secs / step > 12.0:
		step *= 2.0
	var s := step
	while s < secs:
		var x := w * s / secs
		c.draw_line(Vector2(x, y - 3), Vector2(x, y + 3), Color(1, 1, 1, 0.25), 1.0)
		s += step
	for sp in spans:
		var x0 := w * (sp.x - t0) / total_frames
		var x1 := maxf(w * (sp.y - t0) / total_frames, x0 + 2.0)
		c.draw_rect(Rect2(x0, y - 3, x1 - x0, 6), C_ACCENT)
	var f := UiKit.mono()
	c.draw_string(f, Vector2(0, 28), "0s", HORIZONTAL_ALIGNMENT_LEFT, -1, 10, UiKit.C_DIM)
	c.draw_string(f, Vector2(w - 60, 28), "%.1fs" % secs, HORIZONTAL_ALIGNMENT_RIGHT, 60, 10, UiKit.C_DIM)


func _open_panel(title: String, color: Color, sub := "") -> VBoxContainer:
	_overlay = Control.new()
	_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_overlay)
	_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var dim := ColorRect.new()
	dim.color = Color(C_INK, 0.45)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_overlay.add_child(dim)
	_result_dim = dim
	# T107 결과 궤적(모든 스테이지): 막 위·패널 아래에 실제로 날아간 길(반투명 점선, 렌즈 튜토리얼은 보였던 길도).
	# 패널은 궤적이 가장 적은 쪽(가운데·왼쪽 40%·오른쪽 40%)에 둔다. V로 패널을 접어 궤적만 본다.
	var side := 0
	var trail: Control = null
	if _stage and _stage.get("flight_trail") != null and _stage.flight_trail.size() > 1:
		trail = preload("res://scenes/ui/ResultTrail.gd").new()
		trail.stage = _stage
		_overlay.add_child(trail)
		side = trail.panel_side()
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if side != 0:
		center.anchor_left = 0.6 if side > 0 else 0.0
		center.anchor_right = 1.0 if side > 0 else 0.4
	_overlay.add_child(center)
	_result_panel = center
	var pc := PanelContainer.new()
	pc.custom_minimum_size = Vector2(380, 0)
	if trail != null:
		trail.mask = pc
	var sb := UiKit.panel_box(28)
	sb.border_color = Color(1, 1, 1, 0.11)
	sb.border_width_top = 2
	sb.border_color = Color(color, 0.9)
	sb.border_width_left = 0
	sb.border_width_right = 0
	sb.border_width_bottom = 0
	pc.add_theme_stylebox_override("panel", sb)
	center.add_child(pc)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 16)
	pc.add_child(v)
	var cap := UiKit.caps_label(title, 12, color)
	cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(cap)
	if sub != "":
		var t := UiKit.title_label(sub, 30)
		t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(t)
	return v


## T107: 결과 패널을 접고 펴기. 접으면 막도 걷어 궤적만 보이고, 아래에 되돌리는 안내 한 줄.
func _toggle_result_panel() -> void:
	var show := not _result_panel.visible
	_result_panel.visible = show
	_result_dim.visible = show
	if _result_hint == null:
		_result_hint = _hud_label("V 결과 다시 보기", 15, C_HULL)
		_result_hint.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
		_result_hint.grow_horizontal = Control.GROW_DIRECTION_BOTH
		_result_hint.position.y -= 40
		_result_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_result_hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_overlay.add_child(_result_hint)
	_result_hint.visible = not show


func _add_buttons(panel: VBoxContainer, buttons: Array[Button]) -> void:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 14)
	panel.add_child(row)
	for b in buttons:
		b.disabled = true
		row.add_child(b)
	var look := "V 궤적만 보기"
	if _stage and _stage.get_node_or_null(StageCamera.NAME) != null:
		look += "  ·  휠·드래그·방향키 둘러보기  ·  F 전체"
	panel.add_child(_label(look, 13, UiKit.C_DIM, true))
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


func _button(text: String, cb: Callable, primary := false) -> Button:
	return UiKit.button(text, cb, Vector2(140, 42), primary)


func _box(fill: Color, border: Color, border_w: int, radius: int) -> StyleBoxFlat:
	return UiKit.box(fill, border, border_w, radius)
