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
var _fuel_bar: BrushBar
var _overlay: Control
## T107 결과 패널 접기(V): 패널(가운데 상자)·어둡게 깐 막·접혔을 때 안내 줄.
var _result_panel: Control
var _result_dim: Control
var _result_hint: Button
var _result_first: Button  # 쪽지의 첫 버튼(다시 펴면 포커스를 돌려준다)
var _trail: Control
## 연료 붓 선 옆 "0.62초". 속도·비행 시간은 화면에서 뺐다(2026-12-28 손글씨 UI — 비행 시간은 결과 쪽지에).
var _fuel_num: Label
var _speed_num: Label  ## 비행 중 속도(연료 줄 끝, 사람 2026-12-28). 출발 전에는 빈칸
## T30 열 게이지(화염 행성이 있는 스테이지만). 연료 줄과 같은 모양, 정보 줄 아래.
var _heat_bar: BrushBar
var _heat_num: Label
const C_HEAT := Color("#FFB547")
## 결과 쪽지 폭과 화면 가장자리 여백.
const NOTE_W := 340.0
const NOTE_MARGIN := 20.0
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
var _layer_now := 0
var _layer_short := false  # 자리가 모자라 지금 층만 글자로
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
var _sign_card := false
var _sign_wait := -1  # 별자리 연출 중이면 그 줄 번호(core/Zodiac.gd)


func _ready() -> void:
	layer = 10
	_stage = get_parent()
	_build_hud()
	if _stage and _stage.has_signal("stage_cleared"):
		_stage.stage_cleared.connect(_on_cleared)
		_stage.stage_failed.connect(_on_failed)
	if _stage and _stage.has_signal("sign_found"):
		_stage.sign_found.connect(_on_sign_found)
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
		_fuel_bar.value = r
		var fc := C_DANGER if r < 0.25 else C_ACCENT
		if _stage.pet_fueled and r <= _stage.PET_FUEL + 0.001:
			fc = GameState.Skins.find("pet", _stage.pet_id).color  # 외계 친구가 채워 준 연료
		_fuel_bar.color = fc
		_set_num(_fuel_num, tr("UI_SECONDS") % _stage.ship.fuel_remaining, C_DANGER if r < 0.25 else C_HULL)
		_refresh_speed()
		if _heat_bar:
			var h: float = _stage.heat
			_heat_bar.value = h
			_heat_bar.color = C_DANGER if h >= 0.7 else C_HEAT
			_set_num(_heat_num, "%d%%" % roundi(h * 100.0), C_DANGER if h >= 0.7 else C_HULL)
	if not _marks.is_empty():
		_refresh_items()


## "속도 400 / 424". 최고 속도에 닿으면 살구색 + "최고 속도"(2026-12-31: 한계가 있다는 것이 보이게).
func _refresh_speed() -> void:
	if not _stage.launched:
		_set_num(_speed_num, "", C_HULL)
		return
	var ship: Node = _stage.ship
	var t := tr("UI_SPEED") % [roundi(ship.velocity.length()), roundi(ship.max_speed)]
	var top: bool = ship.cap_level > 0.0
	_set_num(_speed_num, t + ("  " + tr("UI_SPEED_MAX") if top else ""), UiKit.C_PEACH if top else C_HULL)


func _set_num(l: Label, text: String, color: Color) -> void:
	if l.text != text:
		l.text = text
	if l.get_meta("c", Color.TRANSPARENT) != color:
		l.set_meta("c", color)
		l.add_theme_color_override("font_color", color)


# --- HUD -----------------------------------------------------------------

func _build_hud() -> void:
	# 상자 받침은 쓰지 않는다: Stage 1·2·6(y≈120)·4(x≈420, y≈60)의 출발 위치를 가린다(T15d 리뷰).
	# 대신 글자에 ink 외곽선을 둘러 궤도 점선이 가로질러도 읽히게 한다.
	# 줄을 촘촘히: Stage 1·2·6 우주선이 y≈120에서 출발한다(묶음은 y 100 안쪽).
	var box := VBoxContainer.new()
	box.position = Vector2(24, 8)
	box.add_theme_constant_override("separation", 0)
	add_child(box)
	_top_box = box

	var sid0 := str(_stage.get("stage_id")) if _stage else ""
	var slot := GameState.slot_of(sid0)
	var dn := str(_stage.get("display_name")) if _stage else ""
	dn = tr(dn)  # 이름은 번역 키
	box.add_child(_hud_label(("%d. %s" % [slot + 1, dn]) if slot >= 0 else dn, 20, C_HULL))
	_fuel_bar = BrushBar.new()
	_fuel_num = _bar_row(box, tr("UI_FUEL"), _fuel_bar)
	_fuel_num.custom_minimum_size.x = 58  # 수치 폭이 바뀌어도 속도 자리가 안 흔들리게
	_speed_num = _hud_label("", 14, C_HULL)
	_fuel_num.get_parent().add_child(_speed_num)
	if _stage and _stage.has_method("has_heat_planet") and _stage.has_heat_planet():
		_heat_bar = BrushBar.new()
		_heat_num = _bar_row(box, tr("UI_HEAT"), _heat_bar)

	_build_key_hint()
	# T48: 큰 맵 준비 단계에만 둘러보기 키 안내(출발하면 지운다).
	if _stage and _stage.has_method("is_big_map") and _stage.is_big_map() and not _stage.get("launched"):
		_look_hint = UiKit.label(_look_text(), 13, UiKit.C_PERI)
		_look_hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
		_look_hint.position = Vector2(24, _look_hint.position.y - 64)
		add_child(_look_hint)


func _look_text() -> String:
	return tr("UI_LOOK_HINT") % [Keys.pan_text(), Keys.text("map")]


## 스테이지 안 설정에서 키를 바꾸고 돌아왔을 때 화면에 적힌 키를 다시 쓴다.
func refresh_keys() -> void:
	_key_hint.free()
	_build_key_hint()
	if _look_hint:
		_look_hint.text = _look_text()
	if _items_toggle:
		_set_items_collapsed(_items_collapsed, false)
	if _prep:
		for b in _prep.find_children("*", "Button", true, false):
			if b is LaunchButton:
				b.refresh_key()


func _build_key_hint() -> void:
	# 재시작·메뉴는 눌러도 된다(마우스만으로 플레이 — 사람 2026-12-28).
	var hint := HBoxContainer.new()
	hint.add_theme_constant_override("separation", 6)
	hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var keys := UiKit.label("%s %s    %s · %s %s  " % [Keys.text("launch"), tr("UI_LAUNCH"), Keys.text("thrust"), tr("UI_CLICK"), tr("UI_THRUST")], 13, UiKit.C_MUTED)
	keys.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hint.add_child(keys)
	hint.add_child(UiKit.text_button("%s %s" % [Keys.text("restart"), tr("UI_RESTART_BIG")], 13, GameState.restart_stage))
	hint.add_child(UiKit.text_button("Esc " + tr("UI_MENU"), 13, _stage.open_menu if _stage and _stage.has_method("open_menu") else GameState.goto_stage_select))
	add_child(hint)
	hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE)
	hint.position = Vector2(24, hint.position.y - 9)
	_key_hint = hint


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
## 이름 + 붓 선 + 수치 한 줄. 수치 라벨을 돌려준다.
func _bar_row(box: VBoxContainer, text: String, bar: BrushBar) -> Label:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	box.add_child(row)
	var name_l := _hud_label(text, 14, UiKit.C_MUTED)
	name_l.custom_minimum_size = Vector2(40, 0)
	row.add_child(name_l)
	row.add_child(bar)
	var num := _hud_label("", 14, C_HULL)
	row.add_child(num)
	return num


# --- 테서랙트 층 (T126a) ------------------------------------------------------

func _build_layer_row() -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(row)
	_layer_box = row
	var m := tr("UI_LAYER_MAP")
	var t := tr("UI_LAYER_TESS")
	var names := [m, t, m]
	if _stage.has_method("tess_layer_count") and _stage.tess_layer_count() == 5:  # T157 이중 테서랙트: 본 맵 셋에 1/3·2/3·3/3
		names = [m + " 1/3", t, m + " 2/3", t, m + " 3/3"]
	for i in names.size():
		if i > 0:
			var arrow := _hud_label("›", 15, UiKit.C_MUTED)
			row.add_child(arrow)
		var l := _hud_label(("■  " if i % 2 == 1 else "●  ") + names[i], 14, UiKit.C_MUTED)
		l.set_meta("full", l.text)
		row.add_child(l)
		_layer_labels.append(l)
	_show_layer(0)
	get_viewport().size_changed.connect(_place_layer_row)


## 층 표시 줄은 위 가운데. 긴 스테이지 이름과 겹치면 이름 오른쪽으로 밀고, 그래도 넘치면 지금 층만 글자로 쓴다(이중 테서랙트 146~).
func _place_layer_row() -> void:
	var vw := get_viewport().get_visible_rect().size.x
	_layer_box.reset_size()
	var w := _layer_box.size.x
	var x := (vw - w) * 0.5
	var from := _top_box.position.x + (_top_box.get_child(0) as Control).get_minimum_size().x + 28.0
	if maxf(x, from) + w > vw - 24.0 and not _layer_short:
		_layer_short = true
		_show_layer(_layer_now)
		return
	_layer_box.position = Vector2(maxf(x, from), 14.0)


func _show_layer(ph: int) -> void:
	_layer_now = ph
	for i in _layer_labels.size():
		var on := i == ph
		var full: String = _layer_labels[i].get_meta("full")
		_layer_labels[i].text = full if on or not _layer_short else full.left(1)
		_layer_labels[i].add_theme_color_override("font_color", C_TESS if on else Color(UiKit.C_MUTED, 0.7))
		_layer_labels[i].add_theme_font_size_override("font_size", UiKit.hand_size(15 if on else (9 if _layer_short else 14)))
	_place_layer_row.call_deferred()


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
		_look_hint = UiKit.label(tr("UI_LOOK_HINT") % [Keys.pan_text(), Keys.text("map")], 13, UiKit.C_PERI)
		_look_hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
		_look_hint.position = Vector2(24, _look_hint.position.y - 64)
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
		var st := UiKit.label(tr("UI_SHIP"), 12, UiKit.C_MUTED)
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
	_item_compact = body_n > 2
	for i in _item_keys.size():
		var item: String = _item_keys[i]
		var b := Button.new()
		b.icon = load(GameState.ITEMS[item].icon)
		b.expand_icon = false
		b.add_theme_constant_override("icon_max_width", 22)
		b.add_theme_constant_override("h_separation", 5)
		b.custom_minimum_size = Vector2(0, 32)
		b.focus_mode = Control.FOCUS_NONE
		b.add_theme_font_size_override("font_size", UiKit.hand_size(14))
		b.add_theme_font_override("font", UiKit.hand_font())
		b.tooltip_text = "%s (%s)  ·  %d" % [tr(GameState.ITEMS[item].name), tr(GameState.ITEMS[item].desc), i + 1]
		b.pressed.connect(_on_item_key.bind(item))
		(ship_row if GameState.is_ship_item(item) else row).add_child(b)
		_item_buttons[item] = b
	_item_hint = UiKit.label("", 11, UiKit.C_MUTED)
	_item_hint.add_theme_font_size_override("font_size", roundi(UiKit.hand_size(14) * 0.78))  # 창이 맵을 덜 가리게 한 줄로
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
	_items_toggle.add_theme_font_override("font", UiKit.hand_font())
	_items_toggle.add_theme_font_size_override("font_size", UiKit.hand_size(14))
	for st in ["normal", "pressed", "focus"]:
		var bx := HandBox.make(Color(C_INK, 0.75), Color(C_HULL, 0.35))
		bx.content_margin_left = 10
		bx.content_margin_right = 10
		_items_toggle.add_theme_stylebox_override(st, bx)
	var hv := HandBox.make(Color(C_ACCENT, 0.12), C_ACCENT)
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
		_items_toggle.text = ("▴ " + tr("UI_ITEMS") if v else "▾ " + tr("UI_ITEMS_FOLD")) + "  " + Keys.text("items")
		_items_toggle.tooltip_text = tr("UI_ITEMS_SHOW_TIP") if v else tr("UI_ITEMS_HIDE_TIP")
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
			_hint_override = tr("UI_ITEM_EMPTY") % tr(GameState.ITEMS[item].name)
		_refresh_items()
		return
	if _selected != item:
		if GameState.available_count(str(_stage.stage_id), item) <= 0:
			_selected = ""
			_hint_override = tr("UI_ITEM_EMPTY") % tr(GameState.ITEMS[item].name)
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
			_hint_override = tr("UI_ITEM_PICK_FIRST")
	elif not GameState.item_fits(_selected, n):
		var only := tr("UI_ITEM_ONLY_ABILITY") if GameState.ITEMS[_selected].get("target", "") == "ability" else tr("UI_ITEM_ONLY_GRAVITY")
		_hint_override = only % tr(GameState.ITEMS[_selected].name)
	elif not _stage.arm_item(path, _selected):
		_hint_override = tr("UI_ITEM_EMPTY") % tr(GameState.ITEMS[_selected].name)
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
	if vk and vk.pressed and not vk.echo and Keys.hit(vk, "result") and _result_panel != null and is_instance_valid(_result_panel):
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
	if Keys.hit(k, "items"):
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
		var t := ("×%d" % left) if (_item_compact or ship_item) else ("%s ×%d" % [tr(GameState.ITEMS[item].short), left])
		if b.text != t:
			b.text = t
		var sel: bool = _stage.has_ship_item(item) if ship_item else item == _selected
		var key := "%s/%s/%s" % [sel, left > 0, b.is_hovered()]
		if b.get_meta("style_key", "") == key:
			continue
		b.set_meta("style_key", key)
		var fill := Color(C_ACCENT, 0.14) if sel else Color(C_INK, 0.9)
		var border := C_ACCENT if sel else Color(C_HULL, 0.35)
		for st in ["normal", "hover", "pressed", "focus"]:
			var bx := HandBox.make(fill if st != "hover" else Color(C_ACCENT, 0.12), border if st != "hover" else C_ACCENT)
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
			hint = tr("UI_ITEM_HINT_SHIP")
		elif _selected == "" and _item_compact:
			var names := []
			for i in keys.size():
				if not GameState.is_ship_item(keys[i]):
					names.append(tr(GameState.ITEMS[keys[i]].short))
			hint = " · ".join(names) + " — " + tr("UI_ITEM_HINT_PICK")
		elif _selected == "":
			hint = tr("UI_ITEM_HINT")
		else:
			hint = tr("UI_ITEM_HINT_SEL") % [tr(GameState.ITEMS[_selected].name), tr(GameState.ITEMS[_selected].desc)]
	if _item_hint.text != hint:
		_item_hint.text = hint


# --- 결과 오버레이 ---------------------------------------------------------

func _on_cleared(star: bool, _fuel_ratio: float) -> void:
	# TC: 마지막 칸(150) = 패널 없이 흰 번짐이 다 찬 뒤 엔딩 크레딧으로(기록은 win()이 이미 저장).
	# 스테이지가 현재 씬일 때만(ReplayRunner·영상 도구 안에서는 씬을 바꾸지 않고 패널 그대로).
	if GameState.is_final_stage(str(_stage.get("stage_id"))) and get_tree().current_scene == _stage:
		get_tree().create_timer(CREDITS_DELAY).timeout.connect(GameState.goto_credits)
		return
	var panel := _open_panel(tr("UI_CLEARED"), C_HULL, UiKit.star_icon(star, 46))
	var id := str(_stage.get("stage_id"))
	panel.add_child(_label(tr("UI_STAR_GOT") if star else tr("UI_STAR_MISSED"), 16, UiKit.C_STAR if star else UiKit.C_MUTED, true))
	panel.add_child(_run_box(id, true))
	# 단원 끝 첫 클리어 보상(T22): win()이 record_clear를 먼저 부르므로 여기서 last_reward가 채워져 있다.
	if not GameState.last_reward.is_empty():
		var parts: PackedStringArray = []
		for item in GameState.last_reward:
			parts.append("%s ×%d" % [tr(GameState.ITEMS[item].name) if GameState.ITEMS.has(item) else item, GameState.last_reward[item]])
		var reward := _label(tr("UI_UNIT_REWARD") + "  " + "  ·  ".join(parts), 14, UiKit.C_STAR, true)
		reward.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART  # 긴 언어에서 쪽지가 넓어지지 않게
		panel.add_child(reward)
	if not GameState.last_rescue.is_empty():
		panel.add_child(_rescue_row(GameState.last_rescue))
	_unlock_row(panel)
	var buttons: Array[Button] = []
	if GameState.has_next_stage(id):
		buttons.append(_button(tr("UI_NEXT_STAGE"), GameState.goto_next_stage, true))
	elif GameState.is_final_stage(id):
		buttons.append(_button(tr("UI_SEE_ENDING"), GameState.goto_credits, true))
	else:
		buttons.append(_button(tr("UI_STAGE_SELECT"), GameState.goto_stage_select))
	buttons.append(_button(tr("UI_TRY_AGAIN"), GameState.restart_stage))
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
	# 처음 구조 = 두 종류(개수 = Rescues.ITEM_N·BONUS_N) — 한 줄씩.
	for g in [[r.item, GameState.Rescues.ITEM_N], [r.get("bonus", ""), GameState.Rescues.BONUS_N]]:
		var it: String = g[0]
		if it == "" or not GameState.ITEMS.has(it):
			continue
		var got := HBoxContainer.new()
		got.add_theme_constant_override("separation", 6)
		got.add_child(UiKit.icon(load(GameState.ITEMS[it].icon), 22))
		got.add_child(_label(tr("UI_RESCUE_ITEM") % [tr(GameState.ITEMS[it].name), g[1]], 14, UiKit.C_STAR))
		v.add_child(got)
	return row


## 별자리를 찾음(사람 2026-12-28): 판이 멈춘 채 주변이 살짝 어두워지고 별이 이어진 뒤(ZodiacSpot.reveal) 카드.
func _on_sign_found(i: int) -> void:
	_sign_wait = i
	var sec: float = _stage.zodiac.REVEAL_SEC + 0.35
	_stage.create_tween().tween_method(_dim_world, 1.0, 0.5, 0.5)
	get_tree().create_timer(sec).timeout.connect(_open_sign_card)


## 별자리만 밝게 두고 스테이지의 나머지 그림을 어둡게(HUD는 다른 층이라 그대로).
func _dim_world(v: float) -> void:
	_stage.modulate = Color(v, v, v, 1.0)
	_stage.zodiac.modulate = Color(1.0 / v, 1.0 / v, 1.0 / v, 1.0)


## 연출 중 R·Enter·Space·왼쪽 클릭 = 카드로 건너뛴다. 추진하던 손이 바로 건너뛰지 않게 처음 SIGN_HOLD초는 삼키기만 한다.
const SIGN_HOLD := 0.4


func _input(event: InputEvent) -> void:
	if _sign_wait < 0:
		return
	var k := event as InputEventKey
	var mb := event as InputEventMouseButton
	if (k and k.pressed and (Keys.hit(k, "restart") or Keys.hit(k, "launch") or Keys.hit(k, "thrust"))) or (mb and mb.pressed and mb.button_index == MOUSE_BUTTON_LEFT):
		get_viewport().set_input_as_handled()
		if not (k and k.echo) and _stage.zodiac.elapsed() >= SIGN_HOLD:
			_open_sign_card()


func _open_sign_card() -> void:
	if _sign_wait < 0:
		return
	var i := _sign_wait
	_sign_wait = -1
	_sign_card = true
	_stage.zodiac.finish_reveal()
	var cam := _stage.get_node_or_null(StageCamera.NAME)
	if cam:
		cam._on_result()
	var key: String = GameState.Zodiac.LIST[i].key
	var glyph := Control.new()
	glyph.custom_minimum_size = Vector2(44, 44)
	glyph.draw.connect(func() -> void: GameState.Zodiac.draw_glyph(glyph, key, glyph.size * 0.5, 17.0, UiKit.C_STAR, 2.4))
	var panel := _open_panel(tr(GameState.Zodiac.name_key(i)), C_HULL, glyph)
	panel.add_child(_label(tr("UI_SIGN_FOUND"), 14, UiKit.C_STAR, true))
	var myth := _label(UiKit.wrap_words(tr(GameState.Zodiac.myth_key(i)), 16, NOTE_W - 44.0), 16, C_HULL, true)
	myth.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	panel.add_child(myth)
	panel.add_child(_label("%d / %d" % [GameState.sign_count(), GameState.Zodiac.LIST.size()], 16, UiKit.C_STAR, true))
	_unlock_row(panel)
	_add_buttons(panel, [_button(tr("UI_RESTART_BIG"), GameState.restart_stage, true)] as Array[Button])


func _on_failed(reason: String) -> void:
	var panel := _open_panel(tr("UI_FAILED"), C_DANGER)
	var why := _label(GameState.fail_text(reason), 16, C_HULL, true)
	why.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	panel.add_child(why)
	panel.add_child(_run_box(str(_stage.get("stage_id")), false))
	_unlock_row(panel)
	var id := str(_stage.get("stage_id"))
	var solution: Button = _button(tr("UI_SOLUTION"), GameState.open_solution.bind(id)) if GameState.solution_ready(id) else null
	_add_buttons(panel, [_button(tr("UI_TRY_AGAIN"), GameState.restart_stage, true)] as Array[Button], solution)


## 새로 열린 꾸미기(core/Skins.gd): 한 줄 알림 + 꾸미러 가기. 한 번 보이면 본 것으로 저장한다.
func _unlock_row(panel: VBoxContainer) -> void:
	var names := GameState.new_unlocks()
	if names.is_empty():
		return
	GameState.mark_unlocks_seen()
	var l := _label(tr("UI_UNLOCKED") % ", ".join(names), 16, UiKit.C_STAR, true)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	panel.add_child(l)
	var b := UiKit.text_button(tr("UI_DRESS_GO") + " →", 14, GameState.goto_ship_dress)
	panel.add_child(b)


## 결과 쪽지 기록(사람 2026-12-08: 플레이 시간 + 부스터를 얼마나·언제 썼는지). 2026-12-28: 구간 숫자 목록·최고 속도는 뺌.
## 클리어면 플레이 시간(머문 시간 합, 재시작 포함) + 시도 횟수가 앞에. 아래 = 부스터 타임라인.
func _run_box(id: String, cleared: bool) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 2)
	var dt: float = _stage.DT
	var t0: int = _stage.launched_at_frame
	var flight := maxf((_stage.frame - t0) * dt, 0.01)
	var spans: Array[Vector2i] = _stage.thrust_spans
	var burn := 0.0
	for sp in spans:
		burn += (sp.y - sp.x) * dt

	var figs := HBoxContainer.new()
	figs.alignment = BoxContainer.ALIGNMENT_CENTER
	figs.add_theme_constant_override("separation", 26)
	v.add_child(figs)
	if cleared:
		var secs := GameState.get_stat(id, "play_seconds")
		var att := int(GameState.get_stat(id, "attempts"))
		figs.add_child(_figure(tr("UI_PLAY_TIME"), _clock(secs), (tr("UI_ATTEMPTS") % att) if att > 0 else ""))
	figs.add_child(_figure(tr("UI_BOOSTER"), tr("UI_SECONDS") % burn, tr("UI_TIMES") % spans.size() if spans.size() > 0 else tr("UI_UNUSED")))
	figs.add_child(_figure(tr("UI_FLIGHT"), tr("UI_SECONDS_1") % flight, ""))

	var line := Control.new()
	line.custom_minimum_size = Vector2(NOTE_W - 40.0, 16)
	line.draw.connect(_draw_burn_line.bind(line, spans, t0, flight / dt))
	v.add_child(line)
	return v


## 큰 수치 하나: 캡션 / 값 / 보조 줄.
func _figure(cap: String, value: String, sub: String) -> VBoxContainer:
	var f := VBoxContainer.new()
	f.add_theme_constant_override("separation", -4)
	f.add_child(UiKit.label(cap, 12, UiKit.C_MUTED, true))
	f.add_child(UiKit.label(value, 18, C_HULL, true))
	if sub != "":
		f.add_child(UiKit.label(sub, 12, UiKit.C_MUTED, true))
	return f


## 초 → "42.3초" / "3:05" / "1:02:05".
func _clock(secs: float) -> String:
	if secs < 60.0:
		return tr("UI_SECONDS_1") % secs
	var t := roundi(secs)
	if t < 3600:
		return "%d:%02d" % [t / 60, t % 60]
	return "%d:%02d:%02d" % [t / 3600, (t / 60) % 60, t % 60]


## 부스터 타임라인: 가는 선 = 비행(출발~끝), 굵은 페리윙클 = 분사 구간, 눈금 = 1초(길면 성기게).
func _draw_burn_line(c: Control, spans: Array[Vector2i], t0: int, total_frames: float) -> void:
	var w := c.size.x
	var y := 8.0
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
		c.draw_line(Vector2(x0, y), Vector2(x1, y + 0.6), UiKit.C_PERI, 6.0, true)


## 결과 쪽지(2026-12-28): 제목 줄(그림 + 글자) 아래에 내용을 쌓을 상자를 돌려준다. 자리는 내용이 다 찬 뒤 _place_note가 정한다.
func _open_panel(title: String, color: Color, art: Control = null) -> VBoxContainer:
	_overlay = Control.new()
	_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_overlay)
	_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var dim := ColorRect.new()
	dim.color = Color(C_INK, 0.35)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_overlay.add_child(dim)
	_result_dim = dim
	# T107 결과 궤적(모든 스테이지): 막 위·쪽지 아래에 실제로 날아간 길. V로 쪽지를 접어 궤적만 본다.
	if _stage and _stage.get("flight_trail") != null and _stage.flight_trail.size() > 1:
		_trail = preload("res://scenes/ui/ResultTrail.gd").new()
		_trail.stage = _stage
		_overlay.add_child(_trail)
	var pc := PanelContainer.new()
	pc.custom_minimum_size = Vector2(NOTE_W, 0)
	pc.add_theme_stylebox_override("panel", UiKit.panel_box(18, Color(C_DANGER, 0.8) if color == C_DANGER else Color(C_HULL, 0.55)))
	_overlay.add_child(pc)
	_result_panel = pc
	if _trail != null:
		_trail.mask = pc
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	pc.add_child(v)
	var head := HBoxContainer.new()
	head.alignment = BoxContainer.ALIGNMENT_CENTER
	head.add_theme_constant_override("separation", 12)
	v.add_child(head)
	if art != null:
		head.add_child(art)
	head.add_child(_label(title, 30, color))
	return v


## 쪽지 자리: 네 구석 중 Goal·궤적을 가장 적게 가리는 곳(ResultTrail.panel_corner). 궤적이 없으면 오른쪽 아래.
func _place_note() -> void:
	# 쪽지가 뜬 프레임에 씬이 바뀌면(R·흐름 테스트) 미뤄 둔 호출이 트리 밖에서 불린다.
	if not is_inside_tree() or _result_panel == null or not is_instance_valid(_result_panel):
		return
	_result_panel.reset_size()
	var view := get_viewport().get_visible_rect().size
	var sz := _result_panel.size
	if _sign_card:  # 별자리 카드: 방금 찾은 별자리에서 가장 먼 구석
		var at: Vector2 = _stage.zodiac.get_global_transform_with_canvas().origin
		var cam := _stage.get_node_or_null(StageCamera.NAME)
		if cam:  # 큰 맵은 곧 전체 보기로 물러난다 — 그때 자리로 고른다
			at = cam.result_canvas_xform() * _stage.zodiac.global_position
		var best := -1.0
		for c: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(0, 1), Vector2(1, 1)]:
			var p := Vector2.ONE * NOTE_MARGIN + (view - sz - Vector2.ONE * NOTE_MARGIN * 2.0) * c
			var d := (p + sz * 0.5).distance_to(at)
			if d > best:
				best = d
				_result_panel.position = p
		return
	_result_panel.position = _trail.panel_corner(sz, NOTE_MARGIN) if _trail != null else view - sz - Vector2.ONE * NOTE_MARGIN


## T107: 결과 패널을 접고 펴기. 접으면 막도 걷어 궤적만 보이고, 아래에 되돌리는 안내 한 줄.
func _toggle_result_panel() -> void:
	var show := not _result_panel.visible
	_result_panel.visible = show
	_result_dim.visible = show
	if _result_hint == null:
		_result_hint = UiKit.button("%s  %s" % [Keys.text("result"), tr("UI_SHOW_RESULT")], _toggle_result_panel, Vector2(200, 38))
		_result_hint.focus_mode = Control.FOCUS_NONE
		_overlay.add_child(_result_hint)
		_result_hint.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 24)
	_result_hint.visible = not show
	if show and _result_first != null and not _result_first.disabled:
		Audio.grab_quietly(_result_first)


func _add_buttons(panel: VBoxContainer, buttons: Array[Button], last: Button = null) -> void:
	# 첫 버튼은 한 줄 가득, 나머지는 "궤적 보기"와 나란히.
	_result_first = buttons[0]
	buttons[0].disabled = true
	panel.add_child(buttons[0])
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	panel.add_child(row)
	var more: Array[Button] = buttons.slice(1)
	more.append(_button(tr("UI_SHOW_PATH"), _toggle_result_panel))
	if last:
		more.append(last)
	for b in more:
		b.disabled = true
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(b)
	buttons = buttons.slice(0, 1) + more
	if _stage and _stage.get_node_or_null(StageCamera.NAME) != null:
		var look := _label(tr("UI_LOOK_HINT") % [Keys.pan_text(), Keys.text("map")], 12, UiKit.C_MUTED, true)
		look.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		panel.add_child(look)
	_place_note.call_deferred()
	get_viewport().size_changed.connect(_place_note)
	# await 대신 시그널 연결: 0.4초 안에 R로 재시작해 HUD가 해제되면 연결이 끊겨 해제된 객체에서 재개하지 않는다.
	get_tree().create_timer(BUTTON_ARM_DELAY).timeout.connect(_arm_buttons.bind(buttons))


func _arm_buttons(buttons: Array[Button]) -> void:
	for b in buttons:
		b.disabled = false
	Audio.grab_quietly(buttons[0])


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
	return UiKit.button(text, cb, Vector2(120, 42), primary)
