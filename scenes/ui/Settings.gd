extends Control

## 설정(사람 2026-12-28): 언어 13개 · 음량 셋 · 키 바꾸기. 고르면 바로 적용되고 저장된다.
## 키보드: 방향키 이동, Enter 고르기, 음량 줄에서 ←→ = 크기, Esc 메뉴. 키 줄에서 Enter를 누른 뒤 새 키를 누른다(Esc 취소).

const LEFT_X := 72.0
const LEFT_W := 480.0
const RIGHT_X := 620.0
const RIGHT_W := 460.0
const TOP := 78.0
const VOLUMES := {"Master": "UI_VOL_MASTER", "Music": "UI_VOL_MUSIC", "SFX": "UI_VOL_SFX"}

var _root: Control
var _lang_btns := {}  # 언어 -> Button
var _bars := {}  # 버스 -> VolumeBar
var _key_btns := {}  # 동작 -> Button
var _key_labels := {}  # 동작 -> Label
var _listen := ""  # 새 키를 기다리는 동작


func _ready() -> void:
	add_child(ObsBackdrop.new())
	_build()
	Audio.grab_quietly(_lang_btns[GameState.locale()])


func _build() -> void:
	_root = Control.new()
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	UiKit.top_bar(_root, tr("UI_BOOK_BACK"), GameState.goto_menu, tr("UI_SETTINGS"))
	var left := _column(LEFT_X, LEFT_W)
	_head(left, "UI_LANGUAGE")
	var grid := GridContainer.new()
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 9)
	grid.add_theme_constant_override("v_separation", 7)
	left.add_child(grid)
	for l in GameState.LOCALES:
		grid.add_child(_lang_button(l))
	_gap(left, 14)
	_head(left, "UI_SOUND")
	for bus in VOLUMES:
		left.add_child(_volume_row(bus))
	var right := _column(RIGHT_X, RIGHT_W)
	right.add_theme_constant_override("separation", 5)
	_head(right, "UI_KEYBOARD")
	for a in Keys.DEFAULTS:
		right.add_child(_key_row(a))
	_gap(right, 2)
	right.add_child(UiKit.button(tr("UI_KEY_RESET"), _on_keys_reset, Vector2(RIGHT_W, 36)))
	var hint := UiKit.label(tr("UI_SETTINGS_HINT"), 12, UiKit.C_DIM, true)
	hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(hint)
	hint.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 6)


func _column(x: float, w: float) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.position = Vector2(x, TOP)
	v.custom_minimum_size.x = w
	_root.add_child(v)
	return v


func _head(box: VBoxContainer, key: String) -> void:
	box.add_child(UiKit.label(tr(key), 17, UiKit.C_PEACH))


func _gap(box: VBoxContainer, h: float) -> void:
	var g := Control.new()
	g.custom_minimum_size.y = h
	box.add_child(g)


# --- 언어 -------------------------------------------------------------------

## 이름은 그 언어로, 그 언어 손글씨로 쓴다(지금 언어를 못 읽어도 찾게).
func _lang_button(l: String) -> Button:
	var on := l == GameState.locale()
	var b := UiKit.button(language_name(l), _on_language.bind(l), Vector2((LEFT_W - 18.0) / 3.0, 38), on)
	b.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	b.add_theme_font_override("font", UiKit.hand_font(UiKit.hand_key(l)))
	b.add_theme_font_size_override("font_size", UiKit.hand_size(15, UiKit.hand_key(l)))
	if on:
		b.add_theme_color_override("font_color", UiKit.C_SEL)
	_lang_btns[l] = b
	return b


static func language_name(l: String) -> String:
	return TranslationServer.get_translation_object(l).get_message("LANG_NAME")


func _on_language(l: String) -> void:
	if l == GameState.locale():
		return
	GameState.set_locale(l)
	_rebuild.call_deferred(l)


func _rebuild(l: String) -> void:
	_root.free()
	_build()
	Audio.grab_quietly(_lang_btns[l])


# --- 음량 -------------------------------------------------------------------

func _volume_row(bus: String) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	var cap := UiKit.label(tr(VOLUMES[bus]), 15, UiKit.C_TEXT)
	cap.custom_minimum_size.x = 120
	row.add_child(cap)
	var bar := VolumeBar.new(270.0)
	bar.color = UiKit.C_SEL
	bar.value = Audio.volume(bus)
	row.add_child(bar)
	var num := UiKit.label(_percent(bar.value), 15, UiKit.C_MUTED)
	row.add_child(num)
	bar.changed.connect(func(v: float) -> void:
		Audio.set_volume(bus, v)
		num.text = _percent(v)
		if bus != "Music":
			Audio.sfx("ui_confirm"))  # 바뀐 크기를 바로 들려준다(음악은 이미 나오고 있다)
	_bars[bus] = bar
	return row


func _percent(v: float) -> String:
	return "%d%%" % roundi(v * 100.0)


# --- 키 ---------------------------------------------------------------------

func _key_row(a: String) -> Button:
	var b := UiKit.button("", _on_key_row.bind(a), Vector2(RIGHT_W, 36))
	var cap := UiKit.label(tr(Keys.LABELS[a]), 15, UiKit.C_TEXT)
	var val := UiKit.label(Keys.text(a), 15, UiKit.C_PEACH)
	val.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	for l: Label in [cap, val]:
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		b.add_child(l)
		l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		l.offset_left = 16
		l.offset_right = -16
	val.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	_key_btns[a] = b
	_key_labels[a] = val
	return b


func _refresh_keys() -> void:
	for a in _key_labels:
		(_key_labels[a] as Label).text = tr("UI_KEY_PRESS") if a == _listen else Keys.text(a)


func _on_key_row(a: String) -> void:
	_listen = a
	_refresh_keys()


func _on_keys_reset() -> void:
	_listen = ""
	Keys.reset()
	_refresh_keys()


func _input(event: InputEvent) -> void:
	if _listen == "":
		return
	var mb := event as InputEventMouseButton
	if mb and mb.pressed:  # 다른 곳을 누르면 취소(그 클릭은 그대로 동작)
		_listen = ""
		_refresh_keys()
		return
	var k := event as InputEventKey
	if k == null:
		return
	get_viewport().set_input_as_handled()
	if not k.pressed or k.echo:
		return
	var a := _listen
	if k.keycode == KEY_ESCAPE:
		_listen = ""
		_refresh_keys()
	elif Keys.assign(a, k.keycode):
		_listen = ""
		_refresh_keys()
	else:
		(_key_labels[a] as Label).text = tr("UI_KEY_BAD")  # 계속 기다린다


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		GameState.goto_menu()
