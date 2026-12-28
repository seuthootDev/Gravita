class_name LaunchButton
extends Button

## 출발 버튼(2026-12-28 손글씨 UI): 피치 손그림 테두리 + "출발" + Enter. 올리면 옅게 찬다.
## 포커스를 받지 않는다(Space가 버튼을 눌러 출발해 버림) — 키는 StageBase가 Enter로 받는다.

const W := 172.0
const H := 50.0


func _init() -> void:
	focus_mode = Control.FOCUS_NONE
	custom_minimum_size = Vector2(W, H)
	tooltip_text = "Enter"
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	text = "출발"
	UiKit.style_button(self, 20, true)
	var key := UiKit.label("Enter", 12, UiKit.C_MUTED)
	key.mouse_filter = Control.MOUSE_FILTER_IGNORE
	alignment = HORIZONTAL_ALIGNMENT_LEFT
	for st in ["normal", "hover", "pressed", "focus"]:
		var b := get_theme_stylebox(st) as HandBox
		b.content_margin_left = 30
	add_child(key)
	key.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT, Control.PRESET_MODE_MINSIZE, 24)
