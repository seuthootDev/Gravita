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
## 클릭 판정: 중심에서 몸체 반경 + PICK_PAD 안(최소 PICK_MIN).
const PICK_PAD := 18.0
const PICK_MIN := 30.0
const ITEM_BAR_MIN_W := 440.0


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
		if _stage.has_method("arm_item") and (GameState.has_any_item() or not GameState.armed_items(sid).is_empty()):
			_build_items()


func _process(_delta: float) -> void:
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
	if _stage and _stage.has_method("has_heat_planet") and _stage.has_heat_planet():
		_build_heat_row(box)

	var hint := _label("Enter 출발   ·   Space 추진   ·   R 재시작   ·   Esc 메뉴", 15, Color(C_HULL, 0.7))
	hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	hint.position = Vector2(24, hint.position.y - 36)
	add_child(hint)
	# T48: 큰 맵 준비 단계에만 둘러보기 키 안내(출발하면 지운다).
	if _stage and _stage.has_method("is_big_map") and _stage.is_big_map() and not _stage.get("launched"):
		_look_hint = _label("휠 확대·축소   ·   드래그·방향키 이동   ·   F 전체 보기", 15, Color(C_GOAL, 0.85))
		_look_hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
		_look_hint.position = Vector2(24, _look_hint.position.y - 60)
		add_child(_look_hint)


## 열 게이지 줄(T30). 이 줄이 있는 스테이지는 HUD가 y≈125까지 내려온다 → 출발 위치를 x<370, y<130에 두지 않는다.
func _build_heat_row(box: VBoxContainer) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	box.add_child(row)
	# "연료"와 같은 폭으로 맞춰 두 바의 왼쪽 끝을 맞춘다.
	var lbl := _hud_label("열", 16, C_HEAT)
	lbl.custom_minimum_size = Vector2(32, 0)
	row.add_child(lbl)
	_heat_bar = ProgressBar.new()
	_heat_bar.custom_minimum_size = Vector2(180, 14)
	_heat_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_heat_bar.show_percentage = false
	_heat_bar.value = 0.0
	_heat_fill = _box(C_HEAT, Color(0, 0, 0, 0), 0, 7)
	_heat_bar.add_theme_stylebox_override("background", _box(Color(C_INK, 0.85), Color(C_HEAT, 0.55), 1, 7))
	_heat_bar.add_theme_stylebox_override("fill", _heat_fill)
	row.add_child(_heat_bar)
	_heat_num = _hud_label("0%", 15, C_NUM)
	_heat_num.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(_heat_num)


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
	var pc := PanelContainer.new()
	pc.size_flags_horizontal = Control.SIZE_SHRINK_END
	dock.add_child(pc)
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
	if _look_hint:
		_look_hint.queue_free()
		_look_hint = null
	if _prep:
		_prep.queue_free()
		_prep = null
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
		if n is Node2D and _stage.is_ancestor_of(n):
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
	var sb := _box(Color(C_INK, 0.82), Color(C_ACCENT, 0.45), 2, 12)
	sb.content_margin_left = 16
	sb.content_margin_right = 12
	sb.content_margin_top = 8
	sb.content_margin_bottom = 8
	pc.add_theme_stylebox_override("panel", sb)
	_prep.add_child(pc)
	_prep.move_child(pc, 0)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	pc.add_child(v)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	v.add_child(row)
	var title := _label("아이템", 16, C_ACCENT)
	title.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(title)
	_item_keys = GameState.shown_items()
	_item_compact = _item_keys.size() > 2
	# T36: 5종이면 제목을 빼서 바 왼쪽 끝을 4종 때 자리(x≈688)에 둔다(제목까지 두면 x≈630 → Stage 9 별에 닿음). 이름은 안내 줄에 있다.
	title.visible = _item_keys.size() < 5
	for i in _item_keys.size():
		var item: String = _item_keys[i]
		var b := Button.new()
		b.icon = load(GameState.ITEMS[item].icon)
		b.expand_icon = false
		b.add_theme_constant_override("icon_max_width", 26)
		b.add_theme_constant_override("h_separation", 8)
		b.custom_minimum_size = Vector2(0, 40)
		b.focus_mode = Control.FOCUS_NONE
		b.add_theme_font_size_override("font_size", 16)
		b.tooltip_text = "%s (%s)" % [GameState.ITEMS[item].name, GameState.ITEMS[item].desc]
		b.pressed.connect(_on_item_key.bind(item))
		row.add_child(b)
		_item_buttons[item] = b
	_item_hint = _label("", 14, C_NUM)
	v.add_child(_item_hint)
	_refresh_items()


## 숫자 키·버튼: 고르지 않은 아이템이면 고른다. 이미 고른 아이템이면 커서 천체에 걸거나 해제한다(커서가 없으면 선택 취소).
func _on_item_key(item: String) -> void:
	if not _items_on:
		return
	_hint_override = ""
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
	if _selected == "" or cur == _selected:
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
	if idx >= 0 and idx < keys.size():
		_on_item_key(keys[idx])
	elif k.keycode == KEY_TAB and not _targets.is_empty():
		var step := -1 if k.shift_pressed else 1
		_cursor = posmod((_cursor if _cursor >= 0 else (-1 if step > 0 else 0)) + step, _targets.size())
		_hint_override = ""
		_refresh_items()
	elif (k.keycode == KEY_BACKSPACE or k.keycode == KEY_DELETE) and _cursor >= 0:
		_stage.disarm_item(str(_stage.get_path_to(_targets[_cursor])))
		_refresh_items()
	elif k.keycode == KEY_ESCAPE and _selected != "":
		_selected = ""
		_hint_override = ""
		_refresh_items()
	else:
		return
	get_viewport().set_input_as_handled()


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
		var t := ("%d  ×%d" % [i + 1, left]) if _item_compact else ("%d  %s  ×%d" % [i + 1, GameState.ITEMS[item].name, left])
		if b.text != t:
			b.text = t
		var col: Color = GameState.ITEMS[item].color
		var sel := item == _selected
		var key := "%s/%s/%s" % [sel, left > 0, b.is_hovered()]
		if b.get_meta("style_key", "") == key:
			continue
		b.set_meta("style_key", key)
		var fill := Color(col, 0.28) if sel else Color(C_INK, 0.9)
		var border := col if sel else Color(col, 0.55 if left > 0 else 0.2)
		for st in ["normal", "hover", "pressed", "focus"]:
			b.add_theme_stylebox_override(st, _box(fill if st != "hover" else Color(col, 0.18), border, 3 if sel else 2, 8))
		var fc := C_HULL if left > 0 or sel else Color(C_HULL, 0.4)
		for fk in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]:
			b.add_theme_color_override(fk, fc)
		b.modulate = Color(1, 1, 1, 1.0 if left > 0 or sel else 0.6)
	var hint := _hint_override
	if hint == "":
		if _selected == "" and _item_compact:
			var names := []
			for i in keys.size():
				names.append("%d %s" % [i + 1, GameState.ITEMS[keys[i]].short])
			hint = "  ·  ".join(names) + "  —  고르고 천체 클릭"
		elif _selected == "":
			hint = "숫자 키·버튼으로 고르고 천체를 클릭  ·  걸린 천체를 클릭하면 해제"
		else:
			hint = "%s (%s) — 천체 클릭  ·  Tab 대상, %d 걸기  ·  Esc 취소" % [
				GameState.ITEMS[_selected].name, GameState.ITEMS[_selected].desc, keys.find(_selected) + 1]
	if _item_hint.text != hint:
		_item_hint.text = hint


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
	# 단원 끝 첫 클리어 보상(T22): win()이 record_clear를 먼저 부르므로 여기서 last_reward가 채워져 있다.
	if not GameState.last_reward.is_empty():
		var parts: PackedStringArray = []
		for item in GameState.last_reward:
			parts.append("%s ×%d" % [GameState.ITEMS[item].name if GameState.ITEMS.has(item) else item, GameState.last_reward[item]])
		panel.add_child(_label("단원 보상  " + "  ·  ".join(parts), 17, UiKit.C_STAR, true))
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
