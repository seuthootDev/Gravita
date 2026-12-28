class_name ObsBackdrop
extends Control

## 메뉴 화면(선택·도감·라이선스) 바탕: 미드나잇 칠 + 옅은 게임 별 바탕. 맨 뒤에 깐다. (격자는 2026-12-28 손글씨 UI에서 뺐다.)

const STARFIELD := preload("res://materials/starfield_bg.tres")


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var bg := ColorRect.new()
	bg.color = UiKit.C_BG
	var sky := ColorRect.new()
	sky.material = STARFIELD
	var veil := ColorRect.new()
	veil.color = Color(UiKit.C_BG, 0.55)
	for l: ColorRect in [bg, sky, veil]:
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(l)
		l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
