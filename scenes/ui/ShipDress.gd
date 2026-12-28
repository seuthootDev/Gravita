extends Control

## 수집품 — 우주선 꾸미기(설계 docs/superpowers/specs/2026-12-28-rewards-zodiac-skins-design.md 4절). 표 = core/Skins.gd, 저장 = GameState.
## 가운데 = 큰 미리보기(불꽃 켠 채 떠 있음), 아래 네 줄 = 몸체·불꽃·성좌의 빛·펫. 열린 것은 넘기는 즉시 입는다. 잠긴 것은 실루엣과 조건만.
## 키보드: ↑↓ 줄, ←→ 바꾸기, Q·E 수집품 탭, Esc 메뉴. 마우스: ◀ ▶.

const Skins := preload("res://scenes/core/Skins.gd")
const RescueBook := preload("res://scenes/ui/RescueBook.gd")
const ROW_H := 52.0
const ROW_W := 620.0
const SHIP_SCALE := 0.62  # big 그림(384×240) 배율

var _part := 0
var _at := {}  # 줄 -> 보고 있는 칸 번호(잠긴 칸일 수 있음)
var _rows: Array[Button] = []
var _values := {}
var _needs := {}
var _ship: Node2D
var _hull: Sprite2D
var _flame: Sprite2D
var _pet: Sprite2D
var _help: Label
var _t := 0.0


func _ready() -> void:
	add_child(ObsBackdrop.new())
	GameState.mark_unlocks_seen()
	UiKit.top_bar(self, tr("UI_BOOK_BACK"), GameState.goto_menu, "", "%s   %s %d / %d" % [GameState.star_text(), tr("UI_ZODIAC"),
		GameState.sign_count(), GameState.Zodiac.LIST.size()])
	UiKit.collection_tabs(self, 2)
	var view := get_viewport_rect().size

	_ship = Node2D.new()
	add_child(_ship)
	_flame = Sprite2D.new()
	_flame.position = Vector2(-31.0 / 0.6 * 6.0, 0) * SHIP_SCALE
	_ship.add_child(_flame)
	_hull = Sprite2D.new()
	_hull.scale = Vector2.ONE * SHIP_SCALE
	_ship.add_child(_hull)
	_pet = Sprite2D.new()
	_pet.position = Vector2(-150, -84)
	_pet.texture_filter = Skins.PET_FILTER
	_ship.add_child(_pet)

	var top := view.y - 40.0 - ROW_H * Skins.PARTS.size()
	for k in Skins.PARTS.size():
		var part: String = Skins.PARTS[k]
		_at[part] = _index(part, GameState.skin(part))
		var r := _make_row(k, part)
		add_child(r)
		r.position = Vector2((view.x - ROW_W) * 0.5, top + ROW_H * k)
		_rows.append(r)
	var reset := UiKit.button(tr("UI_DRESS_RESET"), _reset, Vector2(180, 42))
	reset.focus_mode = Control.FOCUS_NONE
	add_child(reset)
	reset.reset_size()
	reset.position = Vector2(view.x - reset.size.x - 28, view.y - 62)
	var hint := UiKit.label(tr("UI_DRESS_HINT"), 12, UiKit.C_MUTED)
	add_child(hint)
	hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 6)
	hint.position.x = 28
	_help = UiKit.label(tr("UI_PET_HELP"), 13, UiKit.C_PEACH, true)
	add_child(_help)
	_help.position = Vector2(0, top - 34)
	_help.size.x = view.x
	_refresh()
	_rows[0].grab_focus()


func _index(part: String, id: String) -> int:
	for i in Skins.LIST[part].size():
		if Skins.LIST[part][i].id == id:
			return i
	return 0


func _make_row(k: int, part: String) -> Button:
	var b := Button.new()
	b.custom_minimum_size = Vector2(ROW_W, ROW_H - 6)
	b.size = b.custom_minimum_size
	b.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
	var on := HandBox.make(Color(UiKit.C_SEL, 0.10), Color(UiKit.C_SEL, 0.8), 2.0)
	for s in ["hover", "pressed", "focus", "hover_pressed"]:
		b.add_theme_stylebox_override(s, on)
	b.focus_entered.connect(func() -> void:
		_part = k
		if _help:
			_help.visible = part == "pet")
	b.mouse_entered.connect(b.grab_focus)
	var cap := UiKit.label(tr(Skins.PART_NAMES[part]), 15, UiKit.C_MUTED)
	cap.position = Vector2(18, 0)
	cap.size = Vector2(190, ROW_H - 6)
	cap.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	cap.clip_text = true
	b.add_child(cap)
	for d: int in [-1, 1]:
		var a := UiKit.text_button("◀" if d < 0 else "▶", 15, _turn.bind(k, d))
		b.add_child(a)
		a.size = Vector2(44, ROW_H - 6)
		a.position = Vector2(212 if d < 0 else ROW_W - 56, 0)
	var val := UiKit.label("", 18, UiKit.C_TEXT, true)
	val.position = Vector2(256, 0)
	val.size = Vector2(ROW_W - 312, ROW_H - 6)
	val.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	b.add_child(val)
	for l in [cap, val]:
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_values[part] = val
	return b


func _input(event: InputEvent) -> void:
	for d: int in [-1, 1]:
		if event.is_action_pressed("ui_left" if d < 0 else "ui_right", true):
			get_viewport().set_input_as_handled()
			_turn(_part, d)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		GameState.goto_menu()
	else:
		UiKit.collection_key(self, event, 2)


func _turn(k: int, d: int) -> void:
	var part: String = Skins.PARTS[k]
	_part = k
	_at[part] = posmod(_at[part] + d, Skins.LIST[part].size())
	GameState.set_skin(part, Skins.LIST[part][_at[part]].id)  # 잠긴 칸이면 저장하지 않는다
	Audio.sfx("ui_move")
	_refresh()


func _reset() -> void:
	for part: String in Skins.PARTS:
		_at[part] = 0
		GameState.set_skin(part, "")
	_refresh()


func _refresh() -> void:
	var sel := {}
	var locked := {}
	for part: String in Skins.PARTS:
		var e: Dictionary = Skins.LIST[part][_at[part]]
		var open := GameState.is_skin_open(part, e.id)
		locked[part] = not open
		sel[part] = e.id
		var v: Label = _values[part]
		v.text = tr(e.name) if open else GameState.skin_need_text(part, e.id)
		v.add_theme_color_override("font_color", UiKit.C_TEXT if open else UiKit.C_DIM)
	if locked.aura:
		sel.aura = ""  # 잠긴 성좌의 빛은 미리 보여 주지 않는다
	Skins.dress(_hull, _flame, sel, true)
	if locked.hull:
		_hull.material = RescueBook.shade_material()
	if locked.flame:
		_flame.self_modulate.a = 1.0
		if _flame.has_node("ShipBlaze"):  # 잠긴 흰 불꽃은 실루엣만
			_flame.get_node("ShipBlaze").visible = false
		_flame.material = RescueBook.shade_material()
	_help.visible = _part == Skins.PARTS.find("pet")
	_pet.visible = sel.pet != ""
	if _pet.visible:
		_pet.texture = Skins.pet_texture(sel.pet)
		_pet.scale = Vector2.ONE * (78.0 / _pet.texture.get_size().y)
		_pet.material = RescueBook.shade_material() if locked.pet else null
		Skins.dress_pet(_pet, sel.aura != "" and not locked.pet)


func _process(delta: float) -> void:
	_t += delta
	var view := get_viewport_rect().size
	_ship.position = Vector2(view.x * 0.5 + 34.0, 232.0 + 9.0 * sin(_t * 1.1))
	_ship.rotation = 0.03 * sin(_t * 0.8)
	var k := 1.0 + 0.09 * sin(_t * 23.0) + 0.05 * sin(_t * 61.0)
	_flame.scale = Vector2(k, 2.0 - k) * SHIP_SCALE
	_pet.position.y = -84.0 + 7.0 * sin(_t * 1.9)
