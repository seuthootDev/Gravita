extends Control

## 구조 도감(INBOX 2026-12-21 10:55): 구조 캡슐로 구한 생명체 12마리. 표 = core/Rescues.gd, 구했는가 = GameState.is_rescued(칸).
## 왼쪽 4×3 카드(구함 = 그림 + 이름, 못 구함 = 실루엣 + ???), 오른쪽 = 고른 카드 크게. 12칸을 다 채우면 완료 줄(특별 보상 = 펫, PLAN TS).
## 키보드: 방향키 이동, Esc 메뉴. 마우스: 카드에 올리면 고름. 글자는 모두 번역 키.

const Rescues := preload("res://scenes/core/Rescues.gd")
const COLUMNS := 4
const CARD := Vector2(196, 156)
const GAP := 12
const C_SHADE := Color("#2B3454")

var _cards: Array[Button] = []
var _p_art: TextureRect
var _p_caps: Label
var _p_name: Label
var _p_info: Label
var _p_item: Label
static var _shade_mat: ShaderMaterial


func _ready() -> void:
	add_child(ObsBackdrop.new())

	var n := GameState.rescue_count()
	var all := n == Rescues.LIST.size()
	UiKit.top_bar(self, tr("UI_BOOK_BACK"), GameState.goto_menu, "", "%d / %d" % [n, Rescues.LIST.size()])
	UiKit.collection_tabs(self, 0)

	var grid := GridContainer.new()
	grid.columns = COLUMNS
	grid.position = Vector2(28, 92)
	grid.add_theme_constant_override("h_separation", GAP)
	grid.add_theme_constant_override("v_separation", GAP)
	add_child(grid)
	for i in Rescues.LIST.size():
		var c := _make_card(i)
		grid.add_child(c)
		_cards.append(c)

	# 오른쪽 정보 패널.
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UiKit.panel_box(18))
	add_child(panel)
	panel.anchor_left = 1.0
	panel.anchor_right = 1.0
	panel.offset_left = -272
	panel.offset_right = -28
	panel.offset_top = 92
	var pv := VBoxContainer.new()
	pv.add_theme_constant_override("separation", 8)
	panel.add_child(pv)
	_p_caps = UiKit.label("", 13, UiKit.C_MUTED)
	pv.add_child(_p_caps)
	_p_art = _art(0, 192)
	pv.add_child(_p_art)
	_p_name = UiKit.label("", 26)
	pv.add_child(_p_name)
	_p_info = _wrapped(13, UiKit.C_MUTED)
	pv.add_child(_p_info)
	_p_item = _wrapped(13, UiKit.C_PEACH)
	pv.add_child(_p_item)
	var how := _wrapped(12, UiKit.C_MUTED)
	how.text = tr("UI_BOOK_DONE" if all else "UI_BOOK_HOW")
	pv.add_child(how)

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
		UiKit.collection_key(self, event, 0)


func _is_saved(i: int) -> bool:
	return GameState.is_rescued(Rescues.LIST[i].stage) if Rescues.LIST[i].stage != "" else false


## 생명체 그림 하나. 못 구했으면 한 색 실루엣.
func _art(i: int, px: int) -> TextureRect:
	var t := UiKit.icon(Rescues.texture(i), px)
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	t.material = null if _is_saved(i) else shade_material()
	return t


## 그림의 알파만 남기고 한 색으로 칠하는 재질(실루엣).
static func shade_material() -> ShaderMaterial:
	if _shade_mat == null:
		var sh := Shader.new()
		sh.code = "shader_type canvas_item;\nuniform vec4 tint : source_color;\nvoid fragment() { COLOR = vec4(tint.rgb, texture(TEXTURE, UV).a); }"
		_shade_mat = ShaderMaterial.new()
		_shade_mat.shader = sh
		_shade_mat.set_shader_parameter("tint", C_SHADE)
	return _shade_mat


func _make_card(i: int) -> Button:
	var saved := _is_saved(i)
	var b := Button.new()
	b.custom_minimum_size = CARD
	var off := HandBox.make(Color(UiKit.C_BG, 0.85), Color(UiKit.C_TEXT, 0.28))
	var on := HandBox.make(Color(UiKit.C_SEL, 0.12), UiKit.C_SEL, 2.5)
	b.add_theme_stylebox_override("normal", off)
	for k in ["hover", "pressed", "focus", "hover_pressed"]:
		b.add_theme_stylebox_override(k, on)
	b.focus_entered.connect(_show_info.bind(i))
	b.mouse_entered.connect(b.grab_focus)
	var art := _art(i, 96)
	art.position = Vector2((CARD.x - 96) * 0.5, 12)
	b.add_child(art)
	var num := UiKit.label("%02d" % (i + 1), 11, UiKit.C_DIM)
	num.position = Vector2(16, 6)
	b.add_child(num)
	var nm := UiKit.label(tr(Rescues.LIST[i].name) if saved else "???", 14, UiKit.C_TEXT if saved else UiKit.C_DIM, true)
	nm.position = Vector2(0, 116)
	nm.size.x = CARD.x
	b.add_child(nm)
	for l in [num, nm]:
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return b


func _show_info(i: int) -> void:
	var r: Dictionary = Rescues.LIST[i]
	var saved := _is_saved(i)
	var slot := GameState.slot_of(r.stage) + 1 if r.stage != "" else 0
	_p_caps.text = "%02d / %02d" % [i + 1, Rescues.LIST.size()]
	_p_art.texture = Rescues.texture(i)
	_p_art.material = null if saved else shade_material()
	_p_name.text = tr(r.name) if saved else "???"
	if slot == 0:
		_p_info.text = tr("UI_BOOK_NOSIGNAL")
	elif not saved and not GameState.is_slot_unlocked(slot - 1):
		_p_info.text = tr("UI_BOOK_SIGNAL").replace("%d", "???")  # 아직 안 열린 칸 번호는 숨긴다(총 칸 수 짐작 방지 — 사람 2026-12-28)
	else:
		_p_info.text = tr("UI_BOOK_FROM" if saved else "UI_BOOK_SIGNAL") % slot
	_p_item.text = "" if slot == 0 else "%s\n%s" % [tr("UI_RESCUE_ITEM") % [tr(GameState.ITEMS[r.item].name), Rescues.ITEM_N],
		tr("UI_RESCUE_ITEM") % [tr(GameState.ITEMS[r.bonus].name), Rescues.BONUS_N]]


func _wrapped(px: int, color: Color) -> Label:
	var l := UiKit.label("", px, color)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = 206
	return l
