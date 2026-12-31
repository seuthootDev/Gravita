class_name LaunchButton
extends Button

## 출발 버튼(2026-12-28 손글씨 UI): 피치 손그림 테두리 + "출발" + 출발 키. 올리면 옅게 찬다.
## 포커스를 받지 않는다(Space가 버튼을 눌러 출발해 버림) — 키(Keys "launch", 처음 Enter)는 StageBase가 받는다.

const W := 172.0
const H := 50.0

var _key: Label


func _init() -> void:
	focus_mode = Control.FOCUS_NONE
	custom_minimum_size = Vector2(W, H)
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	text = tr("UI_LAUNCH")
	UiKit.style_button(self, 20, true)
	var key := UiKit.label(Keys.text("launch"), 12, UiKit.C_MUTED)
	key.mouse_filter = Control.MOUSE_FILTER_IGNORE
	alignment = HORIZONTAL_ALIGNMENT_LEFT
	for st in ["normal", "hover", "pressed", "focus"]:
		var b := get_theme_stylebox(st) as HandBox
		b.content_margin_left = 30
	var text_w := UiKit.hand_font().get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, UiKit.hand_size(20)).x
	custom_minimum_size.x = maxf(W, 30.0 + text_w + 16.0 + key.get_minimum_size().x + 24.0)
	add_child(key)
	_key = key
	key.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT, Control.PRESET_MODE_MINSIZE, 24)


## 키를 바꾼 뒤(스테이지 안 설정).
func refresh_key() -> void:
	_key.text = Keys.text("launch")
	_key.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT, Control.PRESET_MODE_MINSIZE, 24)
