extends Control

## 수집품 — 황도 12궁(설계 docs/superpowers/specs/2026-12-28-rewards-zodiac-skins-design.md 4절). 표 = core/Zodiac.gd, 찾았는가 = GameState.has_sign.
## 찾음 = 별자리·이름·신화·스테이지 번호 / 못 찾음 = 이름 없이 신화 한 줄만(찾는 힌트, 번호는 알려 주지 않음) / 아직 안 열린 스테이지 = 신화도 ???.
## 키보드: 방향키 이동, Q·E 수집품 탭, Esc 메뉴. 마우스: 카드에 올리면 고름.

const Zodiac := preload("res://scenes/core/Zodiac.gd")
const COLUMNS := 4
const CARD := Vector2(196, 156)
const GAP := 12
const PANEL_W := 208.0
const C_GOLD := Color("#FFE0A0")

var _cards: Array[Button] = []
var _sel := 0
var _p_art: Control
var _p_name: Label
var _p_myth: Label
var _p_info: Label


func _ready() -> void:
	add_child(ObsBackdrop.new())
	var n := GameState.sign_count()
	UiKit.top_bar(self, tr("UI_BOOK_BACK"), GameState.goto_menu, "", "%d / %d" % [n, Zodiac.LIST.size()])
	UiKit.collection_tabs(self, 1)

	var grid := GridContainer.new()
	grid.columns = COLUMNS
	grid.position = Vector2(28, 92)
	grid.add_theme_constant_override("h_separation", GAP)
	grid.add_theme_constant_override("v_separation", GAP)
	add_child(grid)
	for i in Zodiac.LIST.size():
		var c := _make_card(i)
		grid.add_child(c)
		_cards.append(c)

	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UiKit.panel_box(18))
	add_child(panel)
	panel.anchor_left = 1.0
	panel.anchor_right = 1.0
	panel.offset_left = -272
	panel.offset_right = -28
	panel.offset_top = 92
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	panel.add_child(v)
	_p_art = Control.new()
	_p_art.custom_minimum_size = Vector2(PANEL_W, 170)
	_p_art.draw.connect(_draw_art)
	v.add_child(_p_art)
	_p_name = UiKit.label("", 24)
	v.add_child(_p_name)
	_p_myth = _wrapped(15, UiKit.C_TEXT)
	v.add_child(_p_myth)
	_p_info = _wrapped(13, UiKit.C_PEACH)
	v.add_child(_p_info)
	var how := _wrapped(12, UiKit.C_MUTED)
	how.text = UiKit.wrap_words(tr("UI_ZODIAC_DONE" if n == Zodiac.LIST.size() else "UI_SIGN_HOW"), 12, PANEL_W)
	v.add_child(how)

	var hint := UiKit.label(tr("UI_BOOK_HINT"), 12, UiKit.C_MUTED)
	add_child(hint)
	hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 6)
	hint.position.x = 28
	_cards[0].grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		GameState.goto_menu()
	else:
		UiKit.collection_key(self, event, 1)


func _open(i: int) -> bool:
	return GameState.is_slot_unlocked(GameState.slot_of(Zodiac.LIST[i].stage))


func _found(i: int) -> bool:
	return GameState.has_sign(Zodiac.LIST[i].stage)


func _make_card(i: int) -> Button:
	var b := Button.new()
	b.custom_minimum_size = CARD
	b.add_theme_stylebox_override("normal", HandBox.make(Color(UiKit.C_BG, 0.85), Color(UiKit.C_TEXT, 0.28)))
	var on := HandBox.make(Color(UiKit.C_SEL, 0.12), UiKit.C_SEL, 2.5)
	for k in ["hover", "pressed", "focus", "hover_pressed"]:
		b.add_theme_stylebox_override(k, on)
	b.focus_entered.connect(_show_info.bind(i))
	b.mouse_entered.connect(b.grab_focus)
	b.draw.connect(_draw_card.bind(b, i))
	var nm := UiKit.label(tr(Zodiac.name_key(i)) if _found(i) else "???", 14, UiKit.C_TEXT if _found(i) else UiKit.C_DIM, true)
	nm.position = Vector2(0, 116)
	nm.size.x = CARD.x
	nm.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(nm)
	return b


func _draw_card(b: Button, i: int) -> void:
	if _found(i):
		Zodiac.draw_figure(b, i, Vector2(CARD.x * 0.5, 64), 46.0, C_GOLD)
		Zodiac.draw_glyph(b, Zodiac.LIST[i].key, Vector2(CARD.x - 24, 24), 9.0, UiKit.C_PEACH, 1.6)
	else:
		# 모양을 미리 알려 주지 않게 별 셋만 흐리게.
		for p: Vector2 in [Vector2(-18, 6), Vector2(2, -14), Vector2(20, 8)]:
			b.draw_circle(Vector2(CARD.x * 0.5, 64) + p, 2.2, UiKit.C_DIM)


func _draw_art() -> void:
	var c := Vector2(PANEL_W * 0.5, 88)
	if _found(_sel):
		Zodiac.draw_figure(_p_art, _sel, c, 72.0, C_GOLD)
		Zodiac.draw_glyph(_p_art, Zodiac.LIST[_sel].key, Vector2(PANEL_W - 18, 18), 14.0, UiKit.C_PEACH, 2.0)
	else:
		for p: Vector2 in [Vector2(-34, 12), Vector2(4, -26), Vector2(38, 16)]:
			_p_art.draw_circle(c + p, 3.0, UiKit.C_DIM)


func _show_info(i: int) -> void:
	_sel = i
	var found := _found(i)
	_p_name.text = tr(Zodiac.name_key(i)) if found else "???"
	_p_myth.text = UiKit.wrap_words(tr(Zodiac.myth_key(i)), 15, PANEL_W) if found or _open(i) else "???"
	_p_info.text = tr("UI_SIGN_AT") % (GameState.slot_of(Zodiac.LIST[i].stage) + 1) if found else ""
	_p_info.visible = found
	_p_art.queue_redraw()


func _wrapped(px: int, color: Color) -> Label:
	var l := UiKit.label("", px, color)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = PANEL_W
	return l
